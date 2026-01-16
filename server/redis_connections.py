import redis
from server.settings import REDIS_DB_CACHE_URL

redis_client = redis.Redis.from_url(REDIS_DB_CACHE_URL, decode_responses=True)
