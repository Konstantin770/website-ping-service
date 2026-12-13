import json

from types import SimpleNamespace
from unittest.mock import Mock

from app.monitoring.worker import run_cycle


def test_worker_writes_status():
    site = SimpleNamespace(
        id=1,
        url="https://example.com",
    )

    redis = Mock()
    checker = Mock(return_value="up")

    run_cycle(
        [site],
        redis,
        timeout=5,
        user_agent="TestAgent",
        ttl=120,
        checker=checker,
    )

    checker.assert_called_once_with(
        site.url, 5, "TestAgent"
    )

    redis.set.assert_called_once()

    args, kwargs = redis.set.call_args

    assert args[0] == "site:status:1"
    assert kwargs["ex"] == 120

    data = json.loads(args[1])

    assert data["status"] == "up"
    assert data["checked_at"]


def test_worker_checks_each_site_once():
    first = SimpleNamespace(
        id=1,
        url="https://example.com",
    )

    second = SimpleNamespace(
        id=2,
        url="https://example.org",
    )

    checker = Mock(return_value="down")
    redis = Mock()

    run_cycle(
        [first, first, second],
        redis,
        timeout=5,
        user_agent="TestAgent",
        ttl=120,
        checker=checker,
    )

    assert checker.call_count == 2
    assert redis.set.call_count == 2
