from fastapi.testclient import TestClient
from main import app, tasks

client = TestClient(app)

def setup_function():
    tasks.clear()

def test_health():
    response = client.get("/health")
    assert response.status_code == 200
    assert response.json() == {"status": "ok"}

def test_create_and_list_task():
    created = client.post("/tasks", json={"title": "Finish ESOF401"})
    assert created.status_code == 201
    assert created.json()["title"] == "Finish ESOF401"
    listed = client.get("/tasks")
    assert listed.status_code == 200
    assert len(listed.json()) == 1

def test_get_missing_task():
    response = client.get("/tasks/999")
    assert response.status_code == 404

def test_reject_blank_title():
    response = client.post("/tasks", json={"title": "   "})
    assert response.status_code == 400
