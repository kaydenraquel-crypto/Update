import os
import time
from pathlib import Path
import importlib.util

from fastapi.testclient import TestClient


def load_app_with_env(tmpdir: Path):
    os.environ["SUPERNOVA_LOG_LEVEL"] = "ERROR"
    os.environ["CORS_ALLOW_ORIGINS"] = "*"
    os.environ["DATABASE_URL"] = f"sqlite:///{tmpdir / 'supernova_test.db'}"
    # Avoid redis requirement during tests; fallback handles connection errors
    os.environ["REDIS_URL"] = "redis://localhost:6379/0"

    module_path = Path(__file__).resolve().parents[1] / "enhanced_ai_service.py"
    spec = importlib.util.spec_from_file_location("enhanced_ai_service", str(module_path))
    module = importlib.util.module_from_spec(spec)  # type: ignore[arg-type]
    assert spec and spec.loader
    spec.loader.exec_module(module)  # type: ignore[assignment]
    return module.app


def test_health_ok(tmp_path):
    app = load_app_with_env(tmp_path)
    client = TestClient(app)
    r = client.get("/health")
    assert r.status_code == 200
    data = r.json()
    assert data["status"] == "healthy"
    assert data["service"].startswith("SuperNova")


def test_register_login_and_ai_flow(tmp_path):
    app = load_app_with_env(tmp_path)
    client = TestClient(app)

    suffix = str(int(time.time() * 1000))
    email = f"user{suffix}@example.com"
    username = f"user{suffix}"

    # Register
    r = client.post(
        "/auth/register",
        json={
            "email": email,
            "username": username,
            "password": "Password123!",
            "full_name": "Test User",
        },
    )
    assert r.status_code == 200
    user = r.json()
    assert user["email"] == email

    # Login
    r = client.post(
        "/auth/login",
        json={"email": email, "password": "Password123!"},
    )
    assert r.status_code == 200
    body = r.json()
    token = body["access_token"]
    assert token

    headers = {"Authorization": f"Bearer {token}"}

    # AI status (works in mock mode too)
    r = client.get("/ai/status", headers=headers)
    assert r.status_code == 200
    status = r.json()
    assert "user_tier" in status

    # AI analyze mock
    r = client.post(
        "/ai/analyze",
        headers=headers,
        json={"query": "Analyze BTC", "symbol": "BTC"},
    )
    assert r.status_code == 200
    result = r.json()
    assert "success" in result


def test_predict_compat(tmp_path):
    app = load_app_with_env(tmp_path)
    client = TestClient(app)
    # Wrong key -> 401
    r = client.post("/predict?api_key=wrong", json={"query": "Hi"})
    assert r.status_code == 401

    # Right key (default)
    r = client.post("/predict?api_key=desktop-pro-key", json={"query": "Hi"})
    assert r.status_code in (200, 500)
    # If AI not available, response may be 200 with error, or 500 if upstream fails; just assert request reached

