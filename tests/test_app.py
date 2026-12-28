from app import app

client = app.test_client()


def test_health():
    assert client.get("/health").status_code == 200


def test_empty_title_is_rejected():
    assert client.post("/api/tasks", json={"title": " "}).status_code == 400


def test_add_finish_delete():
    created = client.post("/api/tasks", json={"title": "Learn Docker"})
    assert created.status_code == 201
    task_id = created.get_json()["id"]

    finished = client.patch(f"/api/tasks/{task_id}")
    assert finished.get_json()["done"] is True

    assert client.delete(f"/api/tasks/{task_id}").status_code == 204
