import logging
import os
import time

from datetime import datetime, timezone

from sqlalchemy import select
from sqlalchemy.exc import SQLAlchemyError
from redis.exceptions import RedisError

from app.core.database import SessionLocal
from app.core.redis import redis_client
from app.sites.models import Site
from app.monitoring.checker import check_site
from app.monitoring.statuses import write_status


logger = logging.getLogger(__name__)


def run_cycle(
    sites,
    redis,
    timeout,
    user_agent,
    ttl,
    checker=check_site,
):
    checked = set()

    for site in sites:
        if site.id in checked:
            continue

        checked.add(site.id)

        status = checker(
            site.url,
            timeout,
            user_agent,
        )

        checked_at = datetime.now(timezone.utc)

        write_status(
            redis,
            site.id,
            status,
            checked_at,
            ttl,
        )

        logger.info(
            "Site ID=%s status=%s",
            site.id,
            status,
        )


def main():
    logging.basicConfig(
        level=logging.INFO,
        format="%(asctime)s %(levelname)s %(message)s",
    )

    interval = int(os.environ["CHECK_INTERVAL"])
    timeout = float(os.environ["HTTP_TIMEOUT"])
    ttl = int(os.environ["STATUS_TTL"])
    user_agent = os.environ["USER_AGENT"]

    if min(interval, timeout, ttl) <= 0:
        raise ValueError("Invalid monitoring settings")

    logger.info("Monitoring worker started")

    while True:
        try:
            with SessionLocal() as db:
                sites = list(
                    db.scalars(select(Site)).all()
                )

            logger.info(
                "Monitoring cycle: %s sites",
                len(sites),
            )

            run_cycle(
                sites,
                redis_client,
                timeout,
                user_agent,
                ttl,
            )

        except (SQLAlchemyError, RedisError):
            logger.exception("Monitoring cycle failed")

        time.sleep(interval)


if __name__ == "__main__":
    main()
