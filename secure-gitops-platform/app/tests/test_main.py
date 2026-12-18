from fastapi.testclient import TestClient

from main import app

client = TestClient(app)


def test_healthz():
    r = client.get("/healthz")
    assert r.status_code == 200
    assert r.json() == {"status": "ok"}


def test_info_has_version():
    r = client.get("/info")
    assert r.status_code == 200
    assert "version" in r.json()
