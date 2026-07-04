from typing import Annotated
from aiohttp import ClientSession

SessionDep = Annotated[ClientSession, "session"]