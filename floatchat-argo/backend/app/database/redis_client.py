# """
# Async Redis client wrapper for caching, rate-limiting, and session storage.

# Uses aioredis (>=2.0). Exposes simple async methods:
# - get(key), set(key, value, ex=None), delete(key), incr(key), close()
# """
# import asyncio
# import logging
# from typing import Any, Optional

# import aioredis

# from app.config import settings

# logger = logging.getLogger(__name__)

# REDIS_URL = getattr(settings, "REDIS_URL", "redis://localhost:6379/0")
# DEFAULT_TTL = getattr(settings, "REDIS_DEFAULT_TTL", 3600)


# class RedisClient:
#     def __init__(self, url: str = None):
#         self._url = url or REDIS_URL
#         self._client: Optional[aioredis.Redis] = None
#         self._lock = asyncio.Lock()

#     async def connect(self):
#         async with self._lock:
#             if self._client is None:
#                 logger.info(f"Connecting to Redis at {self._url}")
#                 self._client = aioredis.from_url(self._url, encoding="utf-8", decode_responses=True)

#     async def get(self, key: str) -> Optional[str]:
#         await self.connect()
#         try:
#             return await self._client.get(key)
#         except Exception as e:
#             logger.debug(f"Redis GET failed for {key}: {e}")
#             return None

#     async def set(self, key: str, value: Any, ex: Optional[int] = None) -> bool:
#         await self.connect()
#         try:
#             await self._client.set(key, value, ex=ex or DEFAULT_TTL)
#             return True
#         except Exception as e:
#             logger.warning(f"Redis SET failed for {key}: {e}")
#             return False

#     async def delete(self, key: str) -> bool:
#         await self.connect()
#         try:
#             await self._client.delete(key)
#             return True
#         except Exception as e:
#             logger.debug(f"Redis DELETE failed for {key}: {e}")
#             return False

#     async def incr(self, key: str) -> int:
#         await self.connect()
#         try:
#             return await self._client.incr(key)
#         except Exception as e:
#             logger.warning(f"Redis INCR failed for {key}: {e}")
#             return 0

#     async def close(self):
#         if self._client:
#             try:
#                 await self._client.close()
#             except Exception:
#                 pass
#             self._client = None
