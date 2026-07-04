from contextlib import asynccontextmanager
import aiohttp
from config.config import settings

@asynccontextmanager
async def get_session():
    async with aiohttp.ClientSession(base_url=settings.API_HOST) as session:
        yield session