from fastapi.testclient import TestClient
from main import app
import pytest
from models.database import fake_db

client = TestClient(app)

@pytest.fixture(autouse=True)
def clear_db():
    """Очищення БД перед кожним тестом для ізольованості."""
    fake_db.clear()
    yield

def test_create_book():
    response = client.post("/books/", json={
        "title": "Гаррі Поттер",
        "author": "Дж. К. Роулінг",
        "description": "Книга про магію",
        "status": "available",
        "year": 1997
    })
    assert response.status_code == 201
    data = response.json()
    assert data["title"] == "Гаррі Поттер"
    assert "id" in data

def test_get_all_books_with_filters_and_sorting():
    client.post("/books/", json={"title": "Кобзар", "author": "Тарас Шевченко", "status": "available", "year": 1840})
    client.post("/books/", json={"title": "Захар Беркут", "author": "Іван Франко", "status": "issued", "year": 1883})

    resp = client.get("/books/")
    assert resp.status_code == 200
    assert len(resp.json()) == 2

    resp = client.get("/books/?author=Тарас Шевченко")
    assert len(resp.json()) == 1
    assert resp.json()[0]["author"] == "Тарас Шевченко"

    resp = client.get("/books/?book_status=issued")
    assert len(resp.json()) == 1
    assert resp.json()[0]["title"] == "Захар Беркут"

    resp = client.get("/books/?sort_by=year")
    assert resp.json()[0]["year"] == 1840
    assert resp.json()[1]["year"] == 1883

def test_get_book_by_id():
    post_resp = client.post("/books/", json={
        "title": "Тіні забутих предків", "author": "М. Коцюбинський", "status": "available", "year": 1911
    })
    book_id = post_resp.json()["id"]

    get_resp = client.get(f"/books/{book_id}")
    assert get_resp.status_code == 200
    assert get_resp.json()["title"] == "Тіні забутих предків"

def test_delete_book_idempotent():
    post_resp = client.post("/books/", json={
        "title": "Лісова пісня", "author": "Леся Українка", "status": "available", "year": 1911
    })
    book_id = post_resp.json()["id"]

    del_resp1 = client.delete(f"/books/{book_id}")
    assert del_resp1.status_code == 204

    del_resp2 = client.delete(f"/books/{book_id}")
    assert del_resp2.status_code == 204
    
    get_resp = client.get(f"/books/{book_id}")
    assert get_resp.status_code == 404