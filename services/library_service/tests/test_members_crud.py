import pytest
from fastapi.testclient import TestClient

from main import app

client = TestClient(app)


def test_create_member_success():
    response = client.post(
        "/members",
        json={"full_name": "Jane Doe", "email": "jane@example.com"},
    )
    assert response.status_code == 201
    data = response.json()
    assert data["full_name"] == "Jane Doe"
    assert data["email"] == "jane@example.com"
    assert "id" in data
    assert "created_at" in data


def test_list_members_returns_created():
    client.post("/members", json={"full_name": "John Smith", "email": "john@example.com"})
    response = client.get("/members")
    assert response.status_code == 200
    items = response.json()
    assert isinstance(items, list)
    emails = [m["email"] for m in items]
    assert "john@example.com" in emails


def test_get_member_by_id():
    create_resp = client.post(
        "/members",
        json={"full_name": "Get Member", "email": "getme@example.com"},
    )
    assert create_resp.status_code == 201
    member_id = create_resp.json()["id"]
    response = client.get(f"/members/{member_id}")
    assert response.status_code == 200
    assert response.json()["full_name"] == "Get Member"
    assert response.json()["id"] == member_id


def test_get_member_not_found():
    response = client.get("/members/99999")
    assert response.status_code == 404
    assert "not found" in response.json().get("detail", "").lower()


def test_update_member():
    create_resp = client.post(
        "/members",
        json={"full_name": "Original Name", "email": "original@example.com"},
    )
    member_id = create_resp.json()["id"]
    response = client.put(
        f"/members/{member_id}",
        json={"full_name": "Updated Name", "email": "updated@example.com"},
    )
    assert response.status_code == 200
    data = response.json()
    assert data["full_name"] == "Updated Name"
    assert data["email"] == "updated@example.com"


def test_delete_member():
    create_resp = client.post(
        "/members",
        json={"full_name": "To Delete", "email": "delete@example.com"},
    )
    member_id = create_resp.json()["id"]
    response = client.delete(f"/members/{member_id}")
    assert response.status_code == 204
    get_resp = client.get(f"/members/{member_id}")
    assert get_resp.status_code == 404


def test_delete_member_not_found():
    response = client.delete("/members/99999")
    assert response.status_code == 404


def test_create_member_duplicate_email_fails():
    email = "duplicate@example.com"
    client.post("/members", json={"full_name": "First", "email": email})
    response = client.post(
        "/members",
        json={"full_name": "Second", "email": email},
    )
    assert response.status_code == 400
    assert "email" in response.json().get("detail", "").lower() or "already" in response.json().get("detail", "").lower()
