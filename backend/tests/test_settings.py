"""Rules for the live site: private sign-up, a real secret key, and the Supabase connection."""

import asyncio
import os
import unittest
from unittest.mock import patch

from pydantic import ValidationError

from app.core import config
from app.db.database import engine_options

KEY = "k" * 40
SUPABASE = "postgresql://postgres.abc:p%40ss@aws-0-x.pooler.supabase.com:6543/postgres"


def make(**values):
    with patch.dict(os.environ, {}, clear=True):
        return config.Settings(_env_file=None, **values)


class SettingsTest(unittest.TestCase):
    def test_a_live_site_needs_its_own_secret_key(self):
        make(DEBUG=True)  # on your own computer the placeholder is fine
        make(DEBUG=False, SECRET_KEY=KEY)
        for bad in (*config.PLACEHOLDER_KEYS, "short-but-secret"):
            with self.assertRaises(ValidationError) as caught:
                make(DEBUG=False, SECRET_KEY=bad)
            self.assertNotIn(bad, str(caught.exception))  # errors end up in the logs

    def test_vercel_is_always_live_and_needs_a_real_database(self):
        with patch.object(config, "ON_VERCEL", True):
            self.assertFalse(make(DEBUG=True, SECRET_KEY=KEY, DATABASE_URL=SUPABASE).DEBUG)
            with self.assertRaises(ValidationError):
                make(SECRET_KEY=KEY)
            with self.assertRaises(ValidationError):
                make(DATABASE_URL=SUPABASE)

    def test_who_may_register(self):
        live = {"DEBUG": False, "SECRET_KEY": KEY}
        self.assertTrue(make(DEBUG=True).may_register("any@example.com"))
        self.assertFalse(make(**live).may_register("any@example.com"))
        mine = make(**live, ALLOWED_EMAILS=" Me@Example.com, two@example.com ")
        self.assertTrue(mine.may_register("me@example.com"))
        self.assertFalse(mine.may_register("other@example.com"))
        self.assertTrue(make(**live, ALLOWED_EMAILS="*").may_register("any@example.com"))

    def test_supabase_address_works_as_copied(self):
        wanted = SUPABASE.replace("postgresql://", "postgresql+asyncpg://")
        for start in ("postgres://", "postgresql://", "postgresql+asyncpg://"):
            copied = SUPABASE.replace("postgresql://", start)
            self.assertEqual(make(DATABASE_URL=f" {copied}?sslmode=require\n").DATABASE_URL, wanted)
        self.assertEqual(make(FRONTEND_URL="https://a.vercel.app/").FRONTEND_URL, "https://a.vercel.app")

    def test_pooler_connection_uses_ssl_and_no_prepared_statement_cache(self):
        options = engine_options(make(DATABASE_URL=SUPABASE).DATABASE_URL)
        args = options["connect_args"]
        self.assertEqual((args["statement_cache_size"], args["prepared_statement_cache_size"]), (0, 0))
        self.assertEqual((args["ssl"], options["poolclass"].__name__), ("require", "NullPool"))
        self.assertNotEqual(args["prepared_statement_name_func"](), args["prepared_statement_name_func"]())

    def test_the_driver_accepts_these_options(self):
        from sqlalchemy.ext.asyncio import create_async_engine

        async def connect():
            url = "postgresql+asyncpg://u:p@127.0.0.1:1/db"  # nothing listens here
            async with create_async_engine(url, **engine_options(url)).connect():
                pass

        with self.assertRaises(OSError):  # refused by the network, not by the driver
            asyncio.run(connect())


if __name__ == "__main__":
    unittest.main()
