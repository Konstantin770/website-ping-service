import logging

from fastapi import APIRouter
from fastapi.responses import JSONResponse

from sqlalchemy import text
from sqlalchemy.exc import SQLAlchemyError
from redis.exceptions import RedisError

from app.core.database import engine
from app.core.redis import redis_client


router = APIRouter()
logger = logging.getLogger(__name__)


@router.get("/health")
def health():
    postgres_status = "ok"
    redis_status = "ok"

    try:
        with engine.connect() as connection:
            connection.execute(text("SELECT 1"))

    except SQLAlchemyError:
        postgres_status = "error"
        logger.warning("PostgreSQL healthcheck failed")

    try:
        if not redis_client.ping():
            redis_status = "error"

    except RedisError:
        redis_status = "error"
        logger.warning("Redis healthcheck failed")

    healthy = (
        postgres_status == "ok"
        and redis_status == "ok"
    )

    return JSONResponse(
        status_code=200 if healthy else 503,
        content={
            "status": "ok" if healthy else "error",
            "postgres": postgres_status,
            "redis": redis_status,
        },
    )
