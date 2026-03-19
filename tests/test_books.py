import pytest
from httpx import AsyncClient, ASGITransport
from sqlalchemy.ext.asyncio import create_async_engine, async_sessionmaker
from main import app
from models.database import get_db, Base

SQLALCHEMY_DATABASE_URL = "sqlite+aiosqlite:///:memory:"
engine_test = create_async_engine(SQLALCHEMY_DATABASE_URL, connect_args={"check_same_thread": False})
TestingSessionLocal = async_sessionmaker(autocommit=False, autoflush=False, bind=engine_test)

async def override_get_db():
    async with TestingSessionLocal() as session:
        yield session

app.dependency_overrides[get_db] = override_get_db

@pytest.fixture(autouse=True)
async def prepare_database():
    """Створює таблиці перед кожним тестом і видаляє після."""
    async with engine_test.begin() as conn:
        await conn.run_sync(Base.metadata.create_all)
    yield
    async with engine_test.begin() as conn:
        await conn.run_sync(Base.metadata.drop_all)

@pytest.fixture
async def client():
    """Асинхронний клієнт для тестів."""
    async with AsyncClient(transport=ASGITransport(app=app), base_url="http://test") as ac:
        yield ac

pytestmark = pytest.mark.asyncio

async def test_create_book(client: AsyncClient):
    response = await client.post("/books/", json={
        "title": "1984", "author": "Джордж Оруелл", "status": "available", "year": 1949
    })
    assert response.status_code == 201
    assert "id" in response.json()

async def test_pagination(client: AsyncClient):
    for i in range(3):
        await client.post("/books/", json={
            "title": f"Book {i}", "author": "Author", "status": "available", "year": 2000 + i
        })
    
    resp = await client.get("/books/?limit=2&offset=1")
    data = resp.json()
    
    assert resp.status_code == 200
    assert len(data) == 2
    assert data[0]["title"] == "Book 1"
    assert data[1]["title"] == "Book 2"