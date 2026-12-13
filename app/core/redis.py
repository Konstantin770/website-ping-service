from redis import Redis

from app.core.config import settings


redis_client = Redis(
    host=settings.redis_host,
    port=settings.redis_port,
    decode_responses=True,
    socket_connect_timeout=3,
    socket_timeout=3,
)


def get_redis():
    return redis_client
