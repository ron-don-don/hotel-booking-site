from typing import Any

import httpx
import pytest_asyncio
from fakeredis.aioredis import FakeRedis
from httpx import AsyncClient, ASGITransport
from sqlalchemy.ext.asyncio import async_sessionmaker, create_async_engine
from fastapi.testclient import TestClient

from service.auth.models import Account
from service.bookings.models import Booking
from service.core.base_model import Base
from service.core.postgresql_db import get_db
from service.core.redis_db import get_redis_db
from service.hotels.models import Hotel, Room
from service.main import app

TEST_DB_URL = "sqlite+aiosqlite:///:memory:"
test_engine = create_async_engine(TEST_DB_URL)
TestSession = async_sessionmaker(test_engine, expire_on_commit=False)

fake_redis = FakeRedis()


@pytest_asyncio.fixture(scope="function", autouse=True)
async def create_test_db():
    async with test_engine.begin() as conn:
        await conn.run_sync(Base.metadata.create_all)
    yield
    async with test_engine.begin() as conn:
        await conn.run_sync(Base.metadata.drop_all)


@pytest_asyncio.fixture(scope="function")
async def client():
    connection = await test_engine.connect()

    async def override_get_db():
        async with TestSession() as session:
            yield session

    async def override_get_redis_db():
        async with fake_redis as redis:
            yield redis

    app.dependency_overrides[get_db] = override_get_db
    app.dependency_overrides[get_redis_db] = override_get_redis_db

    async with AsyncClient(transport=ASGITransport(app), base_url="http://test") as ac:
        yield ac

    app.dependency_overrides.clear()
    await connection.close()
