"""Tests for registration and login."""


def test_register_returns_user(client):
    resp = client.post(
        "/api/auth/register",
        json={"email": "alice@example.com", "password": "password123"},
    )
    assert resp.status_code == 201
    body = resp.json()
    assert body["email"] == "alice@example.com"
    assert "hashed_password" not in body


def test_register_duplicate_email_conflicts(client):
    payload = {"email": "bob@example.com", "password": "password123"}
    assert client.post("/api/auth/register", json=payload).status_code == 201
    assert client.post("/api/auth/register", json=payload).status_code == 409


def test_login_success_returns_token(client):
    client.post(
        "/api/auth/register",
        json={"email": "carol@example.com", "password": "password123"},
    )
    resp = client.post(
        "/api/auth/login",
        json={"email": "carol@example.com", "password": "password123"},
    )
    assert resp.status_code == 200
    assert resp.json()["access_token"]


def test_login_wrong_password_rejected(client):
    client.post(
        "/api/auth/register",
        json={"email": "dave@example.com", "password": "password123"},
    )
    resp = client.post(
        "/api/auth/login",
        json={"email": "dave@example.com", "password": "wrongpassword"},
    )
    assert resp.status_code == 401
