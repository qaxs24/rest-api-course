import pytest
import fakeredis.aioredis
from httpx import AsyncClient, ASGITransport
from sqlalchemy.ext.asyncio import create_async_engine, async_sessionmaker
from main import app
from models.database import get_db, Base
from core.redis_client import get_redis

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

@pytest.fixture(autouse=True)
async def mock_redis_env():
    """Створює ізольований Redis клієнт у правильному Event Loop для кожного тесту"""
    client = fakeredis.FakeAsyncRedis(decode_responses=True)
    
    async def override_get_redis():
        yield client
        
    app.dependency_overrides[get_redis] = override_get_redis
    
    yield client
    
    await client.flushall()
    app.dependency_overrides.pop(get_redis, None)

@pytest.fixture
async def unauth_client():
    """Асинхронний клієнт БЕЗ токена."""
    async with AsyncClient(transport=ASGITransport(app=app), base_url="http://test") as ac:
        yield ac

@pytest.fixture
async def auth_client(unauth_client: AsyncClient):
    """Асинхронний клієнт З ВАЛІДНИМ JWT токеном."""
    await unauth_client.post("/auth/register", json={
        "username": "test_user", "password": "secure_password"
    })
    
    resp = await unauth_client.post("/auth/login", data={
        "username": "test_user", "password": "secure_password"
    })
    token = resp.json()["access_token"]
    
    unauth_client.headers = {"Authorization": f"Bearer {token}"}
    yield unauth_client

pytestmark = pytest.mark.asyncio

async def test_unauthorized_access(unauth_client: AsyncClient):
    """Перевіряємо, що без токена захищений ендпоінт віддає 401 Unauthorized"""
    response = await unauth_client.post("/books/", json={
        "title": "1984", "author": "Джордж Оруелл", "status": "available", "year": 1949
    })
    assert response.status_code == 401

async def test_auth_flow(unauth_client: AsyncClient):
    """Перевірка реєстрації, логіну та роботи Refresh Token"""
    reg_resp = await unauth_client.post("/auth/register", json={
        "username": "admin", "password": "123"
    })
    assert reg_resp.status_code == 201

    login_resp = await unauth_client.post("/auth/login", data={
        "username": "admin", "password": "123"
    })
    assert login_resp.status_code == 200
    tokens = login_resp.json()
    assert "access_token" in tokens
    assert "refresh_token" in tokens

    refresh_resp = await unauth_client.post("/auth/refresh", json={
        "refresh_token": tokens["refresh_token"]
    })
    assert refresh_resp.status_code == 200
    assert "access_token" in refresh_resp.json()

async def test_create_book(auth_client: AsyncClient):
    """Створення книги з валідним токеном"""
    response = await auth_client.post("/books/", json={
        "title": "1984", "author": "Джордж Оруелл", "status": "available", "year": 1949
    })
    assert response.status_code == 201
    assert "id" in response.json()

async def test_pagination(auth_client: AsyncClient):
    """Отримання книг з пагінацією та токеном"""
    for i in range(3):
        await auth_client.post("/books/", json={
            "title": f"Book {i}", "author": "Author", "status": "available", "year": 2000 + i
        })
    
    resp = await auth_client.get("/books/?limit=2&offset=1")
    data = resp.json()
    
    assert resp.status_code == 200
    assert len(data) == 2
    assert data[0]["title"] == "Book 1"
    assert data[1]["title"] == "Book 2"

async def test_rate_limit_anonymous(unauth_client: AsyncClient):
    """Тест 1: Анонімний юзер. Ліміт 2 запити. 3-й має дати 429."""
    
    resp1 = await unauth_client.get("/books/")
    assert resp1.status_code == 200

    resp2 = await unauth_client.get("/books/")
    assert resp2.status_code == 200

    resp3 = await unauth_client.get("/books/")
    assert resp3.status_code == 429
    assert resp3.json()["detail"] == "Too many requests. Please try again later."


async def test_rate_limit_authenticated(auth_client: AsyncClient):
    """Тест 2: Авторизований юзер. Ліміт 10 запитів. 11-й має дати 429."""
    
    for _ in range(10):
        resp = await auth_client.get("/books/")
        assert resp.status_code == 200

    resp11 = await auth_client.get("/books/")
    assert resp11.status_code == 429
    assert resp11.json()["detail"] == "Too many requests. Please try again later."