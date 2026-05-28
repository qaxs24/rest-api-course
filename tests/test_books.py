import pytest
from app import app
from models.database import books_db

@pytest.fixture
def client():
    app.config['TESTING'] = True
    with app.test_client() as client:
        yield client

@pytest.fixture(autouse=True)
def clear_db():
    books_db.clear()
    yield

def test_create_book(client):
    response = client.post("/books/", json={
        "title": "Майстер і Маргарита",
        "author": "М. Булгаков",
        "status": "available",
        "year": 1967
    })
    assert response.status_code == 201
    assert "id" in response.get_json()

def test_get_all_books(client):
    client.post("/books/", json={"title": "Книга 1", "author": "Автор", "status": "available", "year": 2000})
    client.post("/books/", json={"title": "Книга 2", "author": "Автор", "status": "issued", "year": 2001})

    resp = client.get("/books/")
    assert resp.status_code == 200
    assert len(resp.get_json()) == 2

def test_get_book_by_id(client):
    post_resp = client.post("/books/", json={
        "title": "1984", "author": "Джордж Оруелл", "status": "available", "year": 1949
    })
    book_id = post_resp.get_json()["id"]

    get_resp = client.get(f"/books/{book_id}")
    assert get_resp.status_code == 200
    assert get_resp.get_json()["title"] == "1984"

def test_delete_book(client):
    post_resp = client.post("/books/", json={
        "title": "Лісова пісня", "author": "Леся Українка", "status": "available", "year": 1911
    })
    book_id = post_resp.get_json()["id"]

    del_resp = client.delete(f"/books/{book_id}")
    assert del_resp.status_code == 204

    get_resp = client.get(f"/books/{book_id}")
    assert get_resp.status_code == 404