import redis.asyncio as redis
from typing import Optional
from app.core.config import settings
from app.core.logging import logger

class AsyncRedisClient:
    """
    Async Redis client wrapper with connection pooling for optimal performance.
    """
    
    def __init__(self):
        self._client: Optional[redis.Redis] = None
        self._pool: Optional[redis.ConnectionPool] = None
    
    async def connect(self):
        """
        Initialize Redis connection with async connection pooling.
        """
        try:
            self._pool = redis.ConnectionPool(
                host=settings.REDIS_HOST,
                port=settings.REDIS_PORT,
                db=settings.REDIS_DB,
                decode_responses=True,
                socket_connect_timeout=2,
                socket_timeout=2,
                max_connections=30,
                socket_keepalive=True,
                health_check_interval=30
            )
            
            self._client = redis.Redis(connection_pool=self._pool)
            await self._client.ping()
            logger.info("Async Redis connection pool established successfully")
        except Exception as e:
            logger.error(f"Failed to connect to Redis: {e}")
            self._client = None
    
    async def get_client(self) -> redis.Redis:
        """
        Get async Redis client instance.
        """
        if self._client is None:
            await self.connect()
        return self._client
    
    async def close(self):
        """
        Close Redis connection pool.
        """
        if self._pool:
            await self._pool.disconnect()
            logger.info("Redis connection pool closed")

_redis_client = AsyncRedisClient()

def get_redis_client() -> AsyncRedisClient:
    """
    Get the global async Redis client instance.
    """
    return _redis_client
