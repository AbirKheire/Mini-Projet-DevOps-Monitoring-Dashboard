"""Route tests using FastAPI's TestClient."""
import pytest
from fastapi.testclient import TestClient

from api.main import app, servers

API_KEY = "dev-secret-key"


@pytest.fixture()
def client():
    servers.clear()
    with TestClient(app) as c:
        yield c


def test_health(client):
    response = client.get("/health")
    assert response.status_code == 200
    assert response.json() == {"status": "ok"}


def test_metrics(client):
    response = client.get("/metrics")
    assert response.status_code == 200
    assert "cpu_percent" in response.json()


def test_create_server_without_key_is_forbidden(client):
    response = client.post("/servers", json={"name": "web1", "host": "localhost", "port": 8080})
    assert response.status_code == 403


def test_create_server_with_key_and_list(client):
    response = client.post(
        "/servers",
        json={"name": "web1", "host": "localhost", "port": 8080},
        headers={"X-API-Key": API_KEY},
    )
    assert response.status_code == 201
    server_id = response.json()["id"]

    listed = client.get("/servers")
    assert listed.status_code == 200
    assert any(s["id"] == server_id for s in listed.json())


def test_get_nonexistent_server_returns_404(client):
    response = client.get("/servers/does-not-exist")
    assert response.status_code == 404
