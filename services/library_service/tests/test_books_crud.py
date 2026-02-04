import pytest
from fastapi.testclient import TestClient

from main import app

client = TestClient(app)


def test_create_book_success():
    response = client.post(
        "/books",
        json={
            "title": "Clean Code",
            "author": "Robert Martin",
            "isbn": "978-0132350884",
            "total_copies": 2,
            "available_copies": 2,
        },
    )
    assert response.status_code == 201
    data = response.json()
    assert data["title"] == "Clean Code"
    assert data["author"] == "Robert Martin"
    assert data["isbn"] == "978-0132350884"
    assert data["total_copies"] == 2
    assert data["available_copies"] == 2
    assert "id" in data
    assert "created_at" in data


def test_create_book_default_copies():
    response = client.post(
        "/books",
        json={"title": "Refactoring", "author": "Martin Fowler", "isbn": "978-0134757599"},
    )
    assert response.status_code == 201
    data = response.json()
    assert data["total_copies"] == 1
    assert data["available_copies"] == 1


def test_list_books_returns_created():
    client.post(
        "/books",
        json={"title": "Design Patterns", "author": "GoF", "isbn": "978-0201633610"},
    )
    response = client.get("/books")
    assert response.status_code == 200
    items = response.json()
    assert isinstance(items, list)
    titles = [b["title"] for b in items]
    assert "Design Patterns" in titles


def test_get_book_by_id():
    create_resp = client.post(
        "/books",
        json={"title": "Get Me", "author": "Author", "isbn": "978-1111111111"},
    )
    assert create_resp.status_code == 201
    book_id = create_resp.json()["id"]
    response = client.get(f"/books/{book_id}")
    assert response.status_code == 200
    assert response.json()["title"] == "Get Me"
    assert response.json()["id"] == book_id


def test_get_book_not_found():
    response = client.get("/books/99999")
    assert response.status_code == 404
    assert "not found" in response.json().get("detail", "").lower()


def test_update_book():
    create_resp = client.post(
        "/books",
        json={"title": "Original", "author": "Author", "isbn": "978-2222222222"},
    )
    book_id = create_resp.json()["id"]
    response = client.put(
        f"/books/{book_id}",
        json={"title": "Updated Title", "author": "New Author"},
    )
    assert response.status_code == 200
    data = response.json()
    assert data["title"] == "Updated Title"
    assert data["author"] == "New Author"
    assert data["isbn"] == "978-2222222222"


def test_delete_book():
    create_resp = client.post(
        "/books",
        json={"title": "To Delete", "author": "Author", "isbn": "978-3333333333"},
    )
    book_id = create_resp.json()["id"]
    response = client.delete(f"/books/{book_id}")
    assert response.status_code == 204
    get_resp = client.get(f"/books/{book_id}")
    assert get_resp.status_code == 404


def test_delete_book_not_found():
    response = client.delete("/books/99999")
    assert response.status_code == 404


def test_create_book_available_exceeds_total_fails():
    response = client.post(
        "/books",
        json={
            "title": "Bad",
            "author": "A",
            "isbn": "978-5555555555",
            "total_copies": 1,
            "available_copies": 2,
        },
    )
    assert response.status_code == 400
    assert "exceed" in response.json().get("detail", "").lower()


def test_create_book_duplicate_isbn_fails():
    isbn = "978-4444444444"
    client.post(
        "/books",
        json={"title": "First", "author": "A", "isbn": isbn},
    )
    response = client.post(
        "/books",
        json={"title": "Second", "author": "B", "isbn": isbn},
    )
    assert response.status_code == 400
    assert "isbn" in response.json().get("detail", "").lower() or "already" in response.json().get("detail", "").lower()
