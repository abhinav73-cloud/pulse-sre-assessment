from app import main
from app.config import SERVICE_NAME, SERVICE_VERSION


def test_healthz_returns_healthy(client):
    response = client.get("/healthz")

    assert response.status_code == 200
    assert response.json() == {"status": "healthy"}


def test_status_has_expected_structure(client):
    response = client.get("/api/v1/status")

    assert response.status_code == 200
    body = response.json()
    assert body["service"] == SERVICE_NAME
    assert body["version"] == SERVICE_VERSION
    assert body["status"] == "running"
    assert isinstance(body["uptime_seconds"], (int, float))
    assert body["uptime_seconds"] >= 0
    assert set(body) == {"service", "version", "status", "uptime_seconds"}


def test_uptime_uses_monotonic_elapsed_time(client, monkeypatch):
    monkeypatch.setattr(main, "START_TIME", 100.0)
    monkeypatch.setattr(main.time, "monotonic", lambda: 142.5)

    response = client.get("/api/v1/status")

    assert response.json()["uptime_seconds"] == 42.5
