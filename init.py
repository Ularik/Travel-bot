from connectors.redis_manager import RedisManager
from config.config import settings

redis_manager = RedisManager(
    host='localhost',
    port=6379,
)