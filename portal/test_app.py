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
    assert "Portail des Services Administratifs" in body


def test_cr001_banner_is_french_and_health_unchanged():
    """CR-001: French banner on the home page, /health contract preserved."""
    body = client().get("/").get_data(as_text=True)
    assert "<html lang='fr'>" in body
    assert "<h1>Portail des Services Administratifs - Pilote</h1>" in body
    assert client().get("/health").get_json()["status"] == "ok"
