import pytest
import pytest_asyncio
from fakeredis.aioredis import FakeRedis
from httpx import AsyncClient, ASGITransport
from sqlalchemy import event
from sqlalchemy.ext.asyncio import async_sessionmaker, create_async_engine

from service.auth.services import AuthService
from service.core.base_model import Base
from service.core.postgresql_db import get_db
from service.core.redis_db import get_redis_db
from service.main import app

TEST_DB_URL = "sqlite+aiosqlite:///:memory:"
test_engine = create_async_engine(TEST_DB_URL)
TestSession = async_sessionmaker(test_engine, expire_on_commit=False)

fake_redis = FakeRedis()

TEST_ADMIN_TOKEN = AuthService.get_admin_token()


@pytest_asyncio.fixture(scope="function", autouse=True)
async def create_test_db():
    async with test_engine.begin() as conn:
        await conn.run_sync(Base.metadata.create_all)
    yield
    async with test_engine.begin() as conn:
        await conn.run_sync(Base.metadata.drop_all)


@pytest_asyncio.fixture(scope="function")
async def ac():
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


@pytest.fixture
def admin_headers():
    from service.tests.conftest import TEST_ADMIN_TOKEN
    return {"Authorization": f"Bearer {TEST_ADMIN_TOKEN}"}


@event.listens_for(test_engine.sync_engine, "connect")
def set_sqlite_pragma(dbapi_connection, connection_record):
    cursor = dbapi_connection.cursor()
    cursor.execute("PRAGMA foreign_keys=ON")
    cursor.close()
