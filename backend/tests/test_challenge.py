"""
Run from the backend folder:  venv\\Scripts\\python -m unittest discover tests

Uses a temporary database, never your real one. To run the same tests on PostgreSQL, set
TEST_DATABASE_URL to an EMPTY test database.
"""

import asyncio
import os
import tempfile
import unittest
from concurrent.futures import ThreadPoolExecutor
from datetime import date, datetime, timedelta, timezone
from pathlib import Path
from unittest.mock import patch

_folder = tempfile.TemporaryDirectory(ignore_cleanup_errors=True)
os.environ["DATABASE_URL"] = (
    os.environ.get("TEST_DATABASE_URL")
    or f"sqlite+aiosqlite:///{Path(_folder.name).as_posix()}/test.db"
)
os.environ["DEBUG"] = "false"
os.environ["SECRET_KEY"] = "only-for-tests-" * 3
os.environ["ALLOWED_EMAILS"] = "*"

from fastapi.testclient import TestClient  # noqa: E402

from app.core.config import settings  # noqa: E402
from app.main import app  # noqa: E402
from app.services import challenge_progress as progress  # noqa: E402
from app.services.challenge_content import get_tracks  # noqa: E402
from app.db.database import async_session  # noqa: E402
from app.services.challenge_content import Task  # noqa: E402
from app.services.challenge_progress import finish_full_days, streaks  # noqa: E402

TODAY = datetime.now(timezone.utc).date()


class ChallengeTest(unittest.TestCase):
    users = 0

    @classmethod
    def setUpClass(cls):
        cls.client = TestClient(app).__enter__()

    @classmethod
    def tearDownClass(cls):
        cls.client.__exit__(None, None, None)

    def setUp(self):
        self.headers = self.new_user()

    def new_user(self):
        ChallengeTest.users += 1
        body = {"email": f"u{self.users}@example.com", "password": "test-pass-1", "name": "Test"}
        response = self.client.post("/api/v1/auth/register", json=body)
        self.assertEqual(response.status_code, 201, response.text)
        return {"Authorization": f"Bearer {response.json()['tokens']['access_token']}"}

    def call(self, method, path, expect=200, headers=None, **body):
        response = self.client.request(
            method, f"/api/v1/challenge{path}", headers=headers or self.headers, json=body or None
        )
        self.assertEqual(response.status_code, expect, response.text)
        return response.json()

    def tick(self, track, day, key, done=True, expect=200, today=TODAY):
        return self.call(
            "PUT", f"/{track}/days/{day}/tasks", expect, key=key, done=done, today=str(today)
        )

    def finish(self, track, day, today=TODAY):
        for task in self.call("GET", f"/{track}/days/{day}")["tasks"]:
            result = self.tick(track, day, task["key"], today=today)
        return result

    def test_every_day_of_every_track_opens(self):
        for slug, track in get_tracks().items():
            self.assertEqual(len(track.days), 100)
            for day in track.days:
                data = self.call("GET", f"/{slug}/days/{day.number}")
                self.assertTrue(data["tasks"] and data["resources"])

    def test_no_day_is_longer_than_six_hours_with_revision(self):
        tracks = get_tracks()
        day_1 = sum(t.day(1).minutes for t in tracks.values())
        self.assertEqual(progress.planned_minutes(tracks, 1), day_1)
        day_8 = sum(t.day(8).minutes + progress.review_minutes(t.day(1)) for t in tracks.values())
        self.assertEqual(progress.planned_minutes(tracks, 8), day_8)
        for number in range(1, 101):
            self.assertLessEqual(progress.planned_minutes(tracks, number), 360, f"day {number}")

    def test_ticks_are_saved_and_day_unlocks_only_when_all_are_done(self):
        keys = [t["key"] for t in self.call("GET", "/dsa/days/1")["tasks"]]
        next_key = self.call("GET", "/dsa/days/2")["tasks"][0]["key"]
        for key in keys[:-1]:
            self.tick("dsa", 1, key)
        self.assertEqual(self.call("GET", "/dsa/days/2")["status"], "locked")
        self.tick("dsa", 2, next_key, expect=409)
        done = self.tick("dsa", 1, keys[-1])
        self.assertEqual(done["status"], "done")
        self.assertEqual(done["review_due"], str(TODAY + timedelta(days=7)))
        self.assertEqual(self.call("GET", "/dsa/days/2")["status"], "current")
        self.tick("dsa", 2, next_key)
        # Tracks are independent
        self.assertEqual(self.call("GET", "/agentic-ai")["current_day"], 1)

    def test_unticking_reopens_the_day(self):
        keys = [t["key"] for t in self.finish("system-design", 1)["tasks"]]
        reopened = self.tick("system-design", 1, keys[0], done=False)
        self.assertEqual((reopened["status"], reopened["review_due"]), ("current", None))

    def test_ticking_twice_is_harmless(self):
        key = self.call("GET", "/dsa/days/1")["tasks"][0]["key"]
        self.tick("dsa", 1, key)
        self.assertEqual(sum(t["done"] for t in self.tick("dsa", 1, key)["tasks"]), 1)

    def test_ticks_sent_at_the_same_moment_still_finish_the_day(self):
        keys = [t["key"] for t in self.call("GET", "/dsa/days/1")["tasks"]]
        with ThreadPoolExecutor(8) as pool:
            list(pool.map(lambda key: self.tick("dsa", 1, key), keys))
        self.assertEqual(self.call("GET", "/dsa/days/1")["status"], "done")

    def test_users_cannot_see_each_others_progress(self):
        self.finish("dsa", 1)
        self.call("PUT", "/dsa/days/1/notes", notes="private")
        other = self.new_user()
        seen = self.call("GET", "/dsa/days/1", headers=other)
        self.assertEqual((seen["notes"], any(t["done"] for t in seen["tasks"])), ("", False))

    def test_notes_do_not_need_an_unlocked_day(self):
        self.call("PUT", "/dsa/days/40/notes", notes="look at Morris traversal")
        day = self.call("GET", "/dsa/days/40")
        self.assertEqual((day["notes"], day["status"]), ("look at Morris traversal", "locked"))

    def test_review_is_refused_until_due(self):
        self.finish("dsa", 1)
        self.call("POST", "/dsa/days/1/review", 409, today=str(TODAY))

    def test_overview_adds_everything_up(self):
        self.finish("dsa", 1)
        data = self.call("GET", f"/overview?today={TODAY}")
        dsa = next(t for t in data["tracks"] if t["slug"] == "dsa")
        self.assertEqual((dsa["days_done"], dsa["done_days"], dsa["current"]["day"]), (1, [1], 2))
        self.assertEqual(dsa["finish_on"], str(TODAY + timedelta(days=99)))
        self.assertEqual((data["current_streak"], data["problems_solved"]), (1, 3))

    def test_bad_requests(self):
        self.call("GET", "/cooking", 404)
        self.call("GET", "/dsa/days/101", 404)
        self.tick("dsa", 1, "lc:999999", expect=404)
        self.tick("dsa", 1, "lc:217", expect=422, today=date(2020, 1, 1))
        response = self.client.get("/api/v1/challenge/dsa")
        self.assertIn(response.status_code, (401, 403))

    def test_reviews_follow_7_30_days(self):
        from app.db.database import async_session
        from app.models.user import User
        from app.services import challenge_progress as cp
        from sqlalchemy import select

        self.finish("dsa", 1)
        email = f"u{self.users}@example.com"
        track = get_tracks()["dsa"]

        async def run():
            async with async_session() as db:
                user = await db.scalar(select(User).where(User.email == email))
                due, seen = TODAY + timedelta(days=7), []
                while due:
                    row = await cp.finish_review(db, user.id, track, track.day(1), due)
                    seen.append((row.review_due - due).days if row.review_due else None)
                    due = row.review_due
                return seen

        self.assertEqual(asyncio.run(run()), [30, None])

    def test_review_through_the_api(self):
        self.finish("dsa", 1, today=TODAY - timedelta(days=1))
        with patch.object(progress, "REVIEW_GAPS", (0, 30)):
            self.finish("dsa", 2)  # due at once
            seen = self.call("GET", f"/overview?today={TODAY}")
            self.assertEqual([(r["day"], r["round"]) for r in seen["reviews"]], [(2, 1)])
            self.assertEqual(seen["review_minutes"], 4)  # two Prove questions
            day = self.call("POST", "/dsa/days/2/review", today=str(TODAY))
        self.assertEqual((day["reviews_done"], day["review_due"]), (1, str(TODAY + timedelta(days=30))))

    def test_item_added_later_does_not_reopen_a_finished_day(self):
        self.finish("dsa", 1)
        tasks = get_tracks()["dsa"].day(1).tasks
        new = [Task("learn:new-a", "learn", "New A"), Task("learn:new-b", "learn", "New B")]
        with patch.object(get_tracks()["dsa"].day(1), "tasks", tasks + new):
            day = self.tick("dsa", 1, "learn:new-a")
            self.assertEqual((day["status"], day["completed_on"]), ("done", str(TODAY)))
            self.assertEqual(self.call("GET", "/dsa/days/2")["status"], "current")

    def test_removing_the_last_open_item_finishes_the_day_at_startup(self):
        async def startup():
            async with async_session() as db:
                return await finish_full_days(db)

        tasks = get_tracks()["dsa"].day(1).tasks
        yesterday = TODAY - timedelta(days=1)
        for task in tasks[:-1]:
            self.tick("dsa", 1, task.key, today=yesterday)
        self.assertEqual(asyncio.run(startup()), 0)
        with patch.object(get_tracks()["dsa"].day(1), "tasks", tasks[:-1]):
            self.assertEqual(self.call("GET", "/dsa/days/1")["status"], "current")
            self.assertEqual(asyncio.run(startup()), 1)
            day = self.call("GET", "/dsa/days/1")
            self.assertEqual((day["status"], day["completed_on"]), ("done", str(yesterday)))
            self.assertEqual(asyncio.run(startup()), 0)

    def test_tick_and_untick_at_the_same_moment_agree_with_the_day(self):
        keys = [t["key"] for t in self.finish("dsa", 1)["tasks"]]
        with ThreadPoolExecutor(2) as pool:
            for _ in range(40):
                list(pool.map(lambda done: self.tick("dsa", 1, keys[0], done=done), (True, False)))
                day = self.call("GET", "/dsa/days/1")
                full = all(t["done"] for t in day["tasks"])
                self.assertEqual(day["status"], "done" if full else "current")
                self.tick("dsa", 1, keys[0])

    def test_login_ignores_capitals_and_tokens_can_be_renewed(self):
        def post(path, **body):
            return self.client.post(f"/api/v1/auth/{path}", json=body)

        account = {"email": "Capital@Example.com", "password": "test-pass-1"}
        self.assertEqual(post("register", name="Test", **account).status_code, 201)
        again = account | {"email": "capital@example.com"}
        self.assertEqual(post("register", name="Test", **again).status_code, 409)
        tokens = post("login", **again).json()["tokens"]
        renewed = post("refresh", refresh_token=tokens["refresh_token"])
        self.assertEqual(renewed.status_code, 200)
        self.call("GET", "/dsa", headers={"Authorization": f"Bearer {renewed.json()['access_token']}"})
        # An access token cannot be used to renew
        self.assertEqual(post("refresh", refresh_token=tokens["access_token"]).status_code, 401)

    def test_sign_up_is_closed_to_other_emails(self):
        body = {"email": "stranger@example.com", "password": "test-pass-1", "name": "Test"}
        with patch.object(settings, "ALLOWED_EMAILS", "me@example.com"):
            self.assertEqual(self.client.post("/api/v1/auth/register", json=body).status_code, 403)
            body["email"] = "ME@example.com"
            self.assertEqual(self.client.post("/api/v1/auth/register", json=body).status_code, 201)

    def test_streaks(self):
        d = lambda n: TODAY - timedelta(days=n)  # noqa: E731
        self.assertEqual(streaks(set(), TODAY), (0, 0))
        self.assertEqual(streaks({d(0), d(1), d(2)}, TODAY), (3, 3))
        self.assertEqual(streaks({d(1), d(2)}, TODAY), (2, 2))  # today is not over yet
        self.assertEqual(streaks({d(2), d(3), d(4)}, TODAY), (0, 3))


if __name__ == "__main__":
    unittest.main()
