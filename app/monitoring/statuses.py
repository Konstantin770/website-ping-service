import json
from datetime import datetime

from redis import Redis


def status_key(site_id: int) -> str:
    return f"site:status:{site_id}"


def read_status(
    redis: Redis,
    site_id: int,
) -> tuple[str, datetime | None]:

    raw = redis.get(status_key(site_id))

    if raw is None:
        return "unknown", None

    try:
        data = json.loads(raw)

        status = data["status"]
        checked_at = datetime.fromisoformat(data["checked_at"])

        if status not in ("up", "down"):
            return "unknown", None

        if checked_at.tzinfo is None:
            return "unknown", None

        return status, checked_at

    except (ValueError, KeyError, TypeError):
        return "unknown", None


def write_status(
    redis: Redis,
    site_id: int,
    status: str,
    checked_at: datetime,
    ttl: int,
):
    data = {
        "status": status,
        "checked_at": checked_at.isoformat(),
    }

    redis.set(
        status_key(site_id),
        json.dumps(data),
        ex=ttl,
    )
