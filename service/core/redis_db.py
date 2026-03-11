from redis.asyncio import Redis

from service.core.config import REDIS_PORT


async def get_redis_db():
    async with Redis(port=REDIS_PORT, host="cache") as redis:
        yield redis
