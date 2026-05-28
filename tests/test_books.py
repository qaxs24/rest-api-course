import pytest
from httpx import AsyncClient, ASGITransport
from mongomock_motor import AsyncMongoMockClient
from main import app
from models.database import get_db

mock_client = AsyncMongoMockClient()
test_db = mock_client.library_db_test

async def override_get_db():
    yield test_db

app.dependency_overrides[get_db] = override_get_db

@pytest.fixture(autouse=True)
async def clean_db():
    """Очищення колекції перед кожним тестом"""
    await test_db.books.delete_many({})
    yield

@pytest.fixture
async def client():
    async with AsyncClient(transport=ASGITransport(app=app), base_url="http://test") as ac:
        yield ac

pytestmark = pytest.mark.asyncio

async def test_create_book(client: AsyncClient):
    response = await client.post("/books/", json={
        "title": "Дюна", "author": "Френк Герберт", "status": "available", "year": 1965
    })
    assert response.status_code == 201
    data = response.json()
    assert "_id" in data

async def test_pagination(client: AsyncClient):
    for i in range(3):
        await client.post("/books/", json={
            "title": f"Book {i}", "author": "Author", "status": "available", "year": 2000 + i
        })
    
    resp = await client.get("/books/?limit=2&offset=1&sort_by=year")
    data = resp.json()
    
    assert resp.status_code == 200
    assert len(data) == 2
    assert data[0]["title"] == "Book 1"
    assert data[1]["title"] == "Book 2"

async def test_delete_book(client: AsyncClient):
    post_resp = await client.post("/books/", json={
        "title": "Книга", "author": "Автор", "status": "available", "year": 2024
    })
    book_id = post_resp.json()["_id"]

    del_resp = await client.delete(f"/books/{book_id}")
    assert del_resp.status_code == 204

    get_resp = await client.get(f"/books/{book_id}")
    assert get_resp.status_code == 404