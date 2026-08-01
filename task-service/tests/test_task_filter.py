"""Tests for the status filter and summary endpoint."""


def _create(client, headers, title, status=None):
    task_id = client.post(
        "/api/tasks", json={"title": title}, headers=headers
    ).json()["id"]
    if status is not None:
        client.patch(
            f"/api/tasks/{task_id}", json={"status": status}, headers=headers
        )
    return task_id


def test_list_filtered_by_status(client, auth_headers):
    _create(client, auth_headers, "a", status="done")
    _create(client, auth_headers, "b", status="in_progress")
    _create(client, auth_headers, "c")  # stays todo

    done = client.get("/api/tasks?status=done", headers=auth_headers).json()
    assert [t["title"] for t in done] == ["a"]

    todo = client.get("/api/tasks?status=todo", headers=auth_headers).json()
    assert [t["title"] for t in todo] == ["c"]


def test_list_without_filter_returns_all(client, auth_headers):
    _create(client, auth_headers, "a", status="done")
    _create(client, auth_headers, "b")
    assert len(client.get("/api/tasks", headers=auth_headers).json()) == 2


def test_summary_counts_by_status(client, auth_headers):
    _create(client, auth_headers, "a", status="done")
    _create(client, auth_headers, "b", status="done")
    _create(client, auth_headers, "c", status="in_progress")
    _create(client, auth_headers, "d")  # todo

    summary = client.get("/api/tasks/summary", headers=auth_headers).json()
    assert summary == {"todo": 1, "in_progress": 1, "done": 2}


def test_summary_is_zero_for_new_user(client, auth_headers):
    summary = client.get("/api/tasks/summary", headers=auth_headers).json()
    assert summary == {"todo": 0, "in_progress": 0, "done": 0}
