"""Approved tests for the Ministry Administrative Services Portal pilot. Test"""
from app import app


def client():
    app.testing = True
    return app.test_client()


def test_health_returns_ok():
    resp = client().get("/health")
    assert resp.status_code == 200
    data = resp.get_json()
    assert data["status"] == "ok"
    assert data["service"] == "ministry-portal"


def test_home_contains_banner():
    resp = client().get("/")
    assert resp.status_code == 200
    body = resp.get_data(as_text=True)
    assert "Ministry Administrative Services Portal" in body
