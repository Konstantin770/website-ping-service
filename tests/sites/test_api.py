import json
from datetime import datetime, timezone
from uuid import UUID, uuid4

import pytest
from fastapi.testclient import TestClient
from sqlalchemy import select, delete

from app.main import app
from app.core.database import SessionLocal
from app.core.redis import redis_client
from app.monitoring.statuses import status_key
from app.sites.models import User, Site


@pytest.fixture
def test_data():
    first = TestClient(app)
    second = TestClient(app)

    url = f"https://{uuid4().hex}.example"

    try:
        yield first, second, url

    finally:
        with SessionLocal() as db:
            site = db.scalar(
                select(Site).where(Site.url == url)
            )

            if site is not None:
                redis_client.delete(status_key(site.id))
                db.delete(site)

            for client in (first, second):
                cookie = client.cookies.get("user_id")

                if cookie:
                    db.execute(
                        delete(User).where(User.id == UUID(cookie))
                    )

                client.close()

            db.commit()


def test_empty_list(test_data):
    client, _, _ = test_data

    response = client.get("/api/sites")

    assert response.status_code == 200
    assert response.json() == []


def test_add_and_duplicate(test_data):
    client, _, url = test_data

    first = client.post(
        "/api/sites",
        json={"url": url},
    )

    second = client.post(
        "/api/sites",
        json={"url": url.upper() + ":443/"},
    )

    assert first.status_code == 200
    assert second.status_code == 200
    assert first.json() == second.json()

    sites = client.get("/api/sites").json()

    assert len(sites) == 1
    assert sites[0]["url"] == url


def test_two_users_one_site(test_data):
    first, second, url = test_data

    result1 = first.post(
        "/api/sites",
        json={"url": url},
    )

    assert result1.status_code == 200
    assert second.get("/api/sites").json() == []

    result2 = second.post(
        "/api/sites",
        json={"url": url},
    )

    assert result2.status_code == 200
    assert result1.json()["id"] == result2.json()["id"]

    assert len(first.get("/api/sites").json()) == 1
    assert len(second.get("/api/sites").json()) == 1

    with SessionLocal() as db:
        sites = db.scalars(
            select(Site).where(Site.url == url)
        ).all()

        assert len(sites) == 1


@pytest.mark.parametrize(
    "url",
    ["localhost", "ftp://example.com", ""],
)
def test_invalid_url(test_data, url):
    client, _, _ = test_data

    response = client.post(
        "/api/sites",
        json={"url": url},
    )

    assert response.status_code == 400
    assert client.get("/api/sites").json() == []


def test_status_from_redis(test_data):
    client, _, url = test_data

    response = client.post(
        "/api/sites",
        json={"url": url},
    )

    assert response.status_code == 200

    site_id = response.json()["id"]
    key = status_key(site_id)

    sites = client.get("/api/sites").json()
    assert sites[0]["status"] == "unknown"

    checked_at = datetime.now(timezone.utc)

    for status in ("up", "down"):
        redis_client.set(
            key,
            json.dumps({
                "status": status,
                "checked_at": checked_at.isoformat(),
            }),
            ex=120,
        )

        sites = client.get("/api/sites").json()

        assert sites[0]["status"] == status
        assert datetime.fromisoformat(
            sites[0]["checked_at"]
        ) == checked_at

        assert 0 < redis_client.ttl(key) <= 120

    redis_client.expire(key, 0)

    sites = client.get("/api/sites").json()

    assert sites[0]["status"] == "unknown"
    assert sites[0]["checked_at"] is None
