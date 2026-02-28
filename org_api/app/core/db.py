from __future__ import annotations

import os
from functools import lru_cache

from sqlalchemy.engine import make_url
from sqlalchemy.ext.asyncio import AsyncEngine, AsyncSession, async_sessionmaker, create_async_engine
from sqlalchemy.pool import NullPool

from app.core.config import settings


def _to_asyncpg_url(raw: str) -> str:
    """Normalize any postgres URL to asyncpg."""
    u = make_url(raw)
    return str(u.set(drivername="postgresql+asyncpg"))


def _should_use_null_pool() -> bool:
    """Avoid reusing connections across different event loops in tests."""
    if settings.env.lower() == "test":
        return True
    # When running via pytest, this env var is commonly present.
    if os.getenv("PYTEST_CURRENT_TEST"):
        return True
    if os.getenv("TESTING") in {"1", "true", "True"}:
        return True
    return False


@lru_cache(maxsize=1)
def get_engine() -> AsyncEngine:
    # Prefer TEST_DATABASE_URL if present (useful for pytest)
    raw_url = settings.test_database_url or settings.database_url
    async_url = _to_asyncpg_url(raw_url)

    kwargs = {
        "echo": False,
        "future": True,
    }
    if _should_use_null_pool():
        kwargs["poolclass"] = NullPool

    return create_async_engine(async_url, **kwargs)


@lru_cache(maxsize=1)
def get_sessionmaker() -> async_sessionmaker[AsyncSession]:
    return async_sessionmaker(get_engine(), expire_on_commit=False, class_=AsyncSession)


async def get_session():
    async with get_sessionmaker()() as session:
        yield session


async def dispose_engine() -> None:
    """Dispose current engine (if it was created)."""
    try:
        eng = get_engine()
    except Exception:
        return
    await eng.dispose()
