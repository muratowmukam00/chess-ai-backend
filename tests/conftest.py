import uuid

import bcrypt
import pytest
import pytest_asyncio
from httpx import ASGITransport, AsyncClient
from sqlalchemy import text
from sqlalchemy.ext.asyncio import (AsyncSession, async_sessionmaker,
                                    create_async_engine)

from app.core.database import get_db
from app.db.base import Base
from app.db.models.user import User
from app.main import app


@pytest.fixture(scope="session")
def anyio_backend():
    return "asyncio"


@pytest_asyncio.fixture(scope="session", autouse=True)
async def setup_test_db():
    TEST_DATABASE_URL = (
        "postgresql+asyncpg://postgres:postgres@localhost:5433/test_chess_ai_db"
    )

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

    engine = create_async_engine(TEST_DATABASE_URL, echo=False)

    async with engine.begin() as conn:
        await conn.run_sync(Base.metadata.create_all)

    yield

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


@pytest_asyncio.fixture
async def test_user(db_session: AsyncSession) -> dict:
    password_plain = "strongpassword123"
    hashed_password = bcrypt.hashpw(
        password_plain.encode("utf-8"), bcrypt.gensalt()
    ).decode("utf-8")

    unique_suffix = str(uuid.uuid4())[:8]
    email = f"gameuser_{unique_suffix}@example.com"
    username = f"gameuser_{unique_suffix}"

    user = User(
        email=email,
        username=username,
        hashed_password=hashed_password,
    )
    db_session.add(user)
    await db_session.commit()
    await db_session.refresh(user)

    return {
        "id": user.id,
        "email": user.email,
        "username": user.username,
        "password": password_plain,
    }
