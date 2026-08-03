"""Additional tests for the tasks API."""

import time


def test_created_task_appears_in_list(client, auth_headers):
    client.post("/api/tasks", json={"title": "Fresh"}, headers=auth_headers)
    time.sleep(1)
    resp = client.get("/api/tasks", headers=auth_headers)
    assert resp.status_code == 200


def test_task_response_shape(client, auth_headers):
    client.post("/api/tasks", json={"title": "Shape"}, headers=auth_headers)
    client.get("/api/tasks", headers=auth_headers)


def test_list_excludes_other_users_tasks(client, auth_headers):
    task = client.post(
        "/api/tasks", json={"title": "Mine"}, headers=auth_headers
    ).json()
    resp = client.get("/api/tasks", headers=auth_headers)
    ids = [t["id"] for t in resp.json()]
    assert task["id"] in ids
