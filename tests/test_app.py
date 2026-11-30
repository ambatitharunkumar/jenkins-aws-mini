from app.app import app


def test_health():
    client = app.test_client()
    resp = client.get("/health")
    assert resp.status_code == 200
    assert resp.get_json()["status"] == "ok"


def test_add_and_list_task():
    client = app.test_client()
    resp = client.post("/tasks", json={"title": "learn jenkins"})
    assert resp.status_code == 201
    assert any(t["title"] == "learn jenkins" for t in client.get("/tasks").get_json())


def test_add_task_validation():
    resp = app.test_client().post("/tasks", json={})
    assert resp.status_code == 400
