# WARNING: these tests delete all tasks. Use a test database only.
import pytest

from app import app, get_db


@pytest.fixture
def client():
    # Runs before each test: empty the table, give a fake browser.
    with get_db() as db:
        db.execute("DELETE FROM tasks")
    return app.test_client()


def test_home_page(client):
    response = client.get("/")
    assert response.status_code == 200
    assert b"Task Manager" in response.data


def test_health(client):
    assert client.get("/health").status_code == 200


def test_ready(client):
    assert client.get("/ready").status_code == 200


def test_create_and_list(client):
    response = client.post("/tasks", json={"title": "Learn Docker"})
    assert response.status_code == 201
    assert client.get("/tasks").get_json()[0]["title"] == "Learn Docker"


def test_title_required(client):
    assert client.post("/tasks", json={}).status_code == 400


def test_finish_task(client):
    task = client.post("/tasks", json={"title": "Test"}).get_json()
    response = client.put(f"/tasks/{task['id']}/done")
    assert response.get_json()["done"] is True


def test_delete_task(client):
    task = client.post("/tasks", json={"title": "Test"}).get_json()
    assert client.delete(f"/tasks/{task['id']}").status_code == 204
    assert client.delete(f"/tasks/{task['id']}").status_code == 404
