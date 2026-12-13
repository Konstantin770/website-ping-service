from fastapi.testclient import TestClient
from redis.exceptions import RedisError
from sqlalchemy.exc import SQLAlchemyError

from app.main import app
from app.core import health


client = TestClient(app)


def test_health():
    response = client.get("/health")

    assert response.status_code == 200
    assert response.json() == {
        "status": "ok",
        "postgres": "ok",
        "redis": "ok",
    }


def test_postgres_unavailable(monkeypatch):
    def fail():
        raise SQLAlchemyError("Database unavailable")

    monkeypatch.setattr(health.engine, "connect", fail)

    response = client.get("/health")

    assert response.status_code == 503
    assert response.json()["postgres"] == "error"


def test_redis_unavailable(monkeypatch):
    def fail():
        raise RedisError("Redis unavailable")

    monkeypatch.setattr(
        health.redis_client, "ping", fail
    )

    response = client.get("/health")

    assert response.status_code == 503
    assert response.json()["redis"] == "error"
