import pytest
from httpx import ASGITransport, AsyncClient
from sqlalchemy.engine import URL
from sqlalchemy.ext.asyncio import (
    AsyncSession,
    async_sessionmaker,
    create_async_engine,
)
from sqlalchemy.pool import NullPool

from app import models
from app.core.config import settings
from app.db.base import Base
from app.db.session import get_db
from app.main import app as fastapi_app

TEST_DATABASE_NAME = "medsystem_test"


def check_test_database() -> None:
    if not TEST_DATABASE_NAME.endswith("_test") or TEST_DATABASE_NAME == settings.postgres_db:
        raise RuntimeError("Refusing to modify a non-test database")


@pytest.fixture
async def engine():
    check_test_database()

    database_url = URL.create(
        drivername="postgresql+asyncpg",
        username=settings.postgres_user,
        password=settings.postgres_password,
        host=settings.postgres_host,
        port=settings.postgres_port,
        database=TEST_DATABASE_NAME,
    )

    if not database_url.database.endswith("_test"):
        raise RuntimeError("Unsafe database name")

    _ = models

    test_engine = create_async_engine(
        database_url,
        poolclass=NullPool,
    )

    try:
        async with test_engine.begin() as conn:
            await conn.run_sync(Base.metadata.create_all)

        yield test_engine

    finally:
        try:
            check_test_database()

            async with test_engine.begin() as conn:
                await conn.run_sync(Base.metadata.drop_all)

        finally:
            await test_engine.dispose()


@pytest.fixture
async def client(engine):
    testing_session_local = async_sessionmaker(
        bind=engine,
        class_=AsyncSession,
        expire_on_commit=False,
    )

    async def override_get_db():
        async with testing_session_local() as session:
            try:
                yield session
            except Exception:
                await session.rollback()
                raise

    fastapi_app.dependency_overrides[get_db] = override_get_db

    transport = ASGITransport(app=fastapi_app)

    try:
        async with AsyncClient(
            transport=transport,
            base_url="http://test",
        ) as test_client:
            yield test_client

    finally:
        fastapi_app.dependency_overrides.clear()
