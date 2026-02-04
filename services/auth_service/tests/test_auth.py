import pytest
from fastapi.testclient import TestClient

# Import after conftest so DATABASE_URL is set
from main import app

client = TestClient(app)


def test_register_success():
    response = client.post(
        "/auth/register",
        json={"email": "newuser@test.com", "password": "secret123"},
    )
    assert response.status_code == 201
    data = response.json()
    assert data["email"] == "newuser@test.com"
    assert "id" in data
    assert "created_at" in data
    assert "hashed_password" not in data
    assert "password" not in data


def test_register_duplicate_email():
    email = "duplicate@test.com"
    client.post("/auth/register", json={"email": email, "password": "secret123"})
    response = client.post(
        "/auth/register",
        json={"email": email, "password": "other456"},
    )
    assert response.status_code == 400
    assert "already registered" in response.json().get("detail", "").lower()


def test_login_success():
    email, password = "loginuser@test.com", "mypass"
    client.post("/auth/register", json={"email": email, "password": password})
    response = client.post("/auth/login", json={"email": email, "password": password})
    assert response.status_code == 200
    data = response.json()
    assert data["access_token"]
    assert data["token_type"] == "bearer"
    assert "hashed_password" not in data


def test_login_wrong_password():
    email = "wrongpass@test.com"
    client.post("/auth/register", json={"email": email, "password": "correct"})
    response = client.post(
        "/auth/login",
        json={"email": email, "password": "wrong"},
    )
    assert response.status_code == 401
    assert "invalid" in response.json().get("detail", "").lower() or "invalid" in str(
        response.json()
    ).lower()


def test_me_requires_auth():
    response = client.get("/auth/me")
    assert response.status_code == 401


def test_me_success():
    email, password = "meuser@test.com", "pass"
    client.post("/auth/register", json={"email": email, "password": password})
    login_resp = client.post("/auth/login", json={"email": email, "password": password})
    assert login_resp.status_code == 200
    token = login_resp.json()["access_token"]
    response = client.get(
        "/auth/me",
        headers={"Authorization": f"Bearer {token}"},
    )
    assert response.status_code == 200
    data = response.json()
    assert data["email"] == email
    assert "id" in data
    assert "created_at" in data
    assert "hashed_password" not in data
