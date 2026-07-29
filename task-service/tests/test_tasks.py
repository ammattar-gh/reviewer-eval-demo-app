"""Tests for task CRUD and ownership scoping."""


def test_requires_authentication(client):
    assert client.get("/api/tasks").status_code == 401


def test_create_and_list_task(client, auth_headers):
    resp = client.post(
        "/api/tasks",
        json={"title": "Write docs", "description": "for the API"},
        headers=auth_headers,
    )
    assert resp.status_code == 201
    created = resp.json()
    assert created["title"] == "Write docs"
    assert created["status"] == "todo"

    listing = client.get("/api/tasks", headers=auth_headers)
    assert listing.status_code == 200
    assert len(listing.json()) == 1


def test_update_task_status(client, auth_headers):
    task_id = client.post(
        "/api/tasks", json={"title": "Ship it"}, headers=auth_headers
    ).json()["id"]

    resp = client.patch(
        f"/api/tasks/{task_id}",
        json={"status": "in_progress"},
        headers=auth_headers,
    )
    assert resp.status_code == 200
    assert resp.json()["status"] == "in_progress"


def test_delete_task(client, auth_headers):
    task_id = client.post(
        "/api/tasks", json={"title": "Temp"}, headers=auth_headers
    ).json()["id"]

    assert client.delete(f"/api/tasks/{task_id}", headers=auth_headers).status_code == 204
    assert client.get(f"/api/tasks/{task_id}", headers=auth_headers).status_code == 404


def test_missing_task_returns_404(client, auth_headers):
    assert client.get("/api/tasks/999", headers=auth_headers).status_code == 404


def test_tasks_are_scoped_to_owner(client):
    # User A creates a task.
    client.post(
        "/api/auth/register",
        json={"email": "a@example.com", "password": "password123"},
    )
    token_a = client.post(
        "/api/auth/login",
        json={"email": "a@example.com", "password": "password123"},
    ).json()["access_token"]
    task_id = client.post(
        "/api/tasks",
        json={"title": "A's secret"},
        headers={"Authorization": f"Bearer {token_a}"},
    ).json()["id"]

    # User B must not see or fetch it.
    client.post(
        "/api/auth/register",
        json={"email": "b@example.com", "password": "password123"},
    )
    token_b = client.post(
        "/api/auth/login",
        json={"email": "b@example.com", "password": "password123"},
    ).json()["access_token"]
    headers_b = {"Authorization": f"Bearer {token_b}"}

    assert client.get("/api/tasks", headers=headers_b).json() == []
    assert client.get(f"/api/tasks/{task_id}", headers=headers_b).status_code == 404
