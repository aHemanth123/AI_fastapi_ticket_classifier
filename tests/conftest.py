# import pytest
# from httpx import AsyncClient
# from sqlalchemy.ext.asyncio import create_async_engine, async_sessionmaker

# from app.main import app
# from app.core.database import Base, get_db
# from app.core.config import settings

# import asyncio
# import pytest

# @pytest.fixture(scope="session")
# def event_loop():
#     """
#     Create an event loop for the entire test session.
#     """
#     loop = asyncio.new_event_loop()
#     yield loop
#     loop.close()

# # ---------------- TEST DATABASE ----------------

# TEST_DATABASE_URL = settings.test_database_url

# engine_test = create_async_engine(TEST_DATABASE_URL, echo=False)
# AsyncSessionTest = async_sessionmaker(engine_test, expire_on_commit=False)


# async def override_get_db():
#     async with AsyncSessionTest() as session:
#         yield session


# app.dependency_overrides[get_db] = override_get_db


# # ---------------- DATABASE SETUP ----------------

# @pytest.fixture(scope="session", autouse=True)
# async def prepare_test_database():
#     async with engine_test.begin() as conn:
#         await conn.run_sync(Base.metadata.create_all)
#     yield
#     async with engine_test.begin() as conn:
#         await conn.run_sync(Base.metadata.drop_all)


# # ---------------- HTTP CLIENT ----------------

# @pytest.fixture
# async def client():
#     async with AsyncClient(app=app, base_url="http://test") as ac:
#         yield ac


# # ---------------- MOCK AI ----------------

# class MockAIClient:
#     async def classify_ticket(self, text: str):
#         return type(
#             "AIResult",
#             (),
#             {
#                 "category": "Billing",
#                 "priority": "High",
#                 "confidence_score": 0.95,
#             },
#         )()


# @pytest.fixture
# def mock_ai(monkeypatch):
#     from app.services import ticket_service
#     monkeypatch.setattr(ticket_service, "LLaMAClient", lambda: MockAIClient())

import pytest
from httpx import AsyncClient
from sqlalchemy.ext.asyncio import create_async_engine, async_sessionmaker

from app.main import app
from app.core.database import Base, get_db
from app.core.config import settings

from sqlalchemy.ext.asyncio import create_async_engine, async_sessionmaker
from sqlalchemy.pool import StaticPool
from app.db.base import Base
import pytest

engine_test = create_async_engine(
    "sqlite+aiosqlite://",
    connect_args={"check_same_thread": False},
    poolclass=StaticPool,
    echo=False,
)

AsyncSessionTest = async_sessionmaker(
    engine_test,
    expire_on_commit=False,
)



# ---------------- TEST DATABASE ENGINE (SQLite) ----------------

TEST_DATABASE_URL = settings.test_database_url


# ---------------- OVERRIDE DB DEPENDENCY ----------------

async def override_get_db():
    async with AsyncSessionTest() as session:
        yield session


app.dependency_overrides[get_db] = override_get_db


# ---------------- PREPARE DATABASE ----------------

@pytest.fixture 
async def prepare_test_database():
    async with engine_test.begin() as conn:
        await conn.run_sync(Base.metadata.drop_all)
        await conn.run_sync(Base.metadata.create_all)
    yield
    await engine_test.dispose()


# ---------------- HTTP CLIENT ----------------

@pytest.fixture
async def client():
    async with AsyncClient(app=app, base_url="http://test") as ac:
        yield ac
# ---------------- MOCK AI CLIENT ----------------

class MockAIClient:
    async def classify_ticket(self, text: str):
        return type(
            "AIResult",
            (),
            {
                "category": "Billing",
                "priority": "High",
                "confidence_score": 0.95,
            },
        )()


@pytest.fixture
def mock_ai(monkeypatch):
    from app.services import ticket_service

    monkeypatch.setattr(
        ticket_service,
        "LLaMAClient",
        lambda: MockAIClient(),
    )
