"""
100 Days Challenge - Database Setup
Async SQLAlchemy engine and session management.
"""

from uuid import uuid4

from sqlalchemy import text
from sqlalchemy.engine import make_url
from sqlalchemy.ext.asyncio import AsyncSession, async_sessionmaker, create_async_engine
from sqlalchemy.orm import DeclarativeBase
from sqlalchemy.pool import NullPool

from app.core.config import settings


def engine_options(database_url: str) -> dict:
    """Driver settings for SQLite, or for PostgreSQL behind a pooler such as Supabase's."""
    url = make_url(database_url)
    if url.get_backend_name() == "sqlite":
        return {"connect_args": {"check_same_thread": False}}
    return {
        # The pooler keeps the connections, and it cannot remember prepared statements
        "poolclass": NullPool,
        "connect_args": {
            "statement_cache_size": 0,
            "prepared_statement_cache_size": 0,
            "prepared_statement_name_func": lambda: f"__asyncpg_{uuid4()}__",
            "ssl": False if url.host in ("localhost", "127.0.0.1") else "require",
        },
    }


engine = create_async_engine(
    # Errors in the log must not show notes or other personal text
    settings.DATABASE_URL, hide_parameters=True, **engine_options(settings.DATABASE_URL)
)

# Session factory
async_session = async_sessionmaker(
    engine,
    class_=AsyncSession,
    expire_on_commit=False,
)


class Base(DeclarativeBase):
    """Base class for all SQLAlchemy models."""
    pass


async def get_db() -> AsyncSession:
    """Dependency that provides an async database session."""
    async with async_session() as session:
        try:
            yield session
        finally:
            await session.close()


async def init_db():
    """Create missing tables. On PostgreSQL, also close them to Supabase's public web API."""
    async with engine.begin() as conn:
        on_postgres = conn.dialect.name == "postgresql"
        if on_postgres:
            # Several copies of the app can start at once: let them take turns
            await conn.execute(text("SELECT pg_advisory_xact_lock(100100)"))
        await conn.run_sync(Base.metadata.create_all)
        if on_postgres:
            # Row level security without policies blocks everyone except the owner, which is this app
            is_open = text("SELECT NOT relrowsecurity FROM pg_class WHERE oid = to_regclass(:name)")
            for name in Base.metadata.tables:
                if await conn.scalar(is_open, {"name": name}):
                    await conn.execute(text(f'ALTER TABLE "{name}" ENABLE ROW LEVEL SECURITY'))
