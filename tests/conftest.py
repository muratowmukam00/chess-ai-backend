# tests/conftest.py

import pytest
import pytest_asyncio
from httpx import ASGITransport, AsyncClient
from sqlalchemy import text
from sqlalchemy.ext.asyncio import (AsyncSession, async_sessionmaker,
                                    create_async_engine)

from app.core.database import get_db
from app.db.base import Base
from app.main import app


@pytest.fixture(scope="session")
def anyio_backend():
    return "asyncio"


@pytest_asyncio.fixture(scope="session", autouse=True)
async def setup_test_db():
    """Создание и удаление тестовой БД."""
    TEST_DATABASE_URL = (
        "postgresql+asyncpg://postgres:postgres@localhost:5433/test_chess_ai_db"
    )

    # Подключаемся к базе данных 'postgres' для создания/удаления тестовой БД
    root_engine = create_async_engine(
        "postgresql+asyncpg://postgres:postgres@localhost:5433/postgres",
        echo=False,
        isolation_level="AUTOCOMMIT",
    )
    async with root_engine.connect() as conn:
        await conn.execute(
            text("DROP DATABASE IF EXISTS test_chess_ai_db WITH (FORCE);")
        )
        await conn.execute(text("CREATE DATABASE test_chess_ai_db;"))

    await root_engine.dispose()

    # Теперь подключаемся к новой тестовой БД для создания таблиц
    engine = create_async_engine(TEST_DATABASE_URL, echo=False)

    async with engine.begin() as conn:
        await conn.run_sync(Base.metadata.create_all)

    yield

    # Удаление тестовой базы данных
    await engine.dispose()
    root_engine = create_async_engine(
        "postgresql+asyncpg://postgres:postgres@localhost:5433/postgres",
        isolation_level="AUTOCOMMIT",
    )
    async with root_engine.connect() as conn:
        await conn.execute(
            text("DROP DATABASE IF EXISTS test_chess_ai_db WITH (FORCE);")
        )
    await root_engine.dispose()


@pytest_asyncio.fixture(scope="function")
async def db_session(setup_test_db) -> AsyncSession:
    """Создает сессию БД для каждого теста и откатывает изменения после."""
    TEST_DATABASE_URL = (
        "postgresql+asyncpg://postgres:postgres@localhost:5433/test_chess_ai_db"
    )
    engine = create_async_engine(TEST_DATABASE_URL, echo=False)
    async_session = async_sessionmaker(engine, expire_on_commit=False)

    async with async_session() as session:
        yield session
        await session.rollback()

    await engine.dispose()


@pytest_asyncio.fixture(scope="function")
async def client(db_session: AsyncSession) -> AsyncClient:
    """Клиент для тестирования, использующий тестовую сессию БД."""
    app.dependency_overrides[get_db] = lambda: db_session

    transport = ASGITransport(app=app)
    async with AsyncClient(transport=transport, base_url="http://test") as ac:
        yield ac

    app.dependency_overrides.clear()


@pytest.fixture
def test_user_data():
    return {
        "email": "test@example.com",
        "username": "testuser",
        "password": "strongpassword123",
    }
