"""Ministry Administrative Services Portal - pilot application for the DevOps capstone.

Minimal Flask app exposing a home page with a release banner and a /health endpoint.
CR-001 (approved change) updates BANNER_TEXT only; /health must keep returning 200/ok.
"""
import os
from datetime import datetime, timezone

from flask import Flask, jsonify

app = Flask(__name__)

# Approved, versioned release banner. Only this constant is in scope for CR-001.
BANNER_TEXT = os.environ.get("BANNER_TEXT", "Portail des Services Administratifs - Pilote")
RELEASE_VERSION = os.environ.get("RELEASE_VERSION", "dev")


@app.get("/")
def home():
    return (
        "<!DOCTYPE html><html lang='fr'><head><meta charset='utf-8'>"
        "<title>Ministry Administrative Services Portal</title></head>"
        f"<body><h1>{BANNER_TEXT}</h1>"
        f"<p>Release: {RELEASE_VERSION}</p>"
        "<p>This is a simulated pilot environment for the DevOps capstone. "
        "No real citizen data is processed here.</p>"
        "</body></html>"
    )


@app.get("/health")
def health():
    return jsonify(
        status="degraded",
        service="ministry-portal",
        time_utc=datetime.now(timezone.utc).isoformat(),
    ), 200


if __name__ == "__main__":
    app.run(host="0.0.0.0", port=int(os.environ.get("APP_PORT", "8000")))
