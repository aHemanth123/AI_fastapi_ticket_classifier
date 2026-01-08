import asyncio
import pytest

from sqlalchemy.ext.asyncio import (
    AsyncSession,
    async_sessionmaker,
    create_async_engine,
)

from app.core.database import Base, get_db
from app.main import app

# 🔹 Test database URL (use a SEPARATE DB)
TEST_DATABASE_URL = "postgresql+asyncpg://tickets_user:tickets_pass@localhost:5432/tickets_test_db"

engine_test = create_async_engine(TEST_DATABASE_URL, echo=False)

TestSessionLocal = async_sessionmaker(
    engine_test,
    expire_on_commit=False,
    class_=AsyncSession,
)

# 🔹 Create tables once per test session
@pytest.fixture(scope="session", autouse=True)
async def create_test_db():
    async with engine_test.begin() as conn:
        await conn.run_sync(Base.metadata.create_all)
    yield
    async with engine_test.begin() as conn:
        await conn.run_sync(Base.metadata.drop_all)


# 🔹 Override FastAPI DB dependency
async def override_get_db():
    async with TestSessionLocal() as session:
        yield session


app.dependency_overrides[get_db] = override_get_db
