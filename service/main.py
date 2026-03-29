import asyncio
from contextlib import asynccontextmanager

import uvicorn
from fastapi import FastAPI
from redis.asyncio import Redis
from starlette import status
from starlette.requests import Request
from starlette.responses import JSONResponse

import asyncpg
import python_multipart
import alembic
import psycopg2

from service.auth.router import auth_router
from service.auth.services import AuthService
from service.bookings.router import booking_router
from service.core.config import REDIS_PORT
from service.core.exceptions import InvalidRoleException, TokenExpiredException, UserAlreadyExistsException
from service.core.postgresql_db import get_db
from service.hotels.router import hotels_router
from service.rooms.router import rooms_router


@asynccontextmanager
async def lifespan(app: FastAPI):
    app.state.redis = await Redis(port=REDIS_PORT, host="cache")
    async for session in get_db():
        auth_service = AuthService(session=session)
        try:
            await auth_service.signup_admin(username="admin", password="password")
        except UserAlreadyExistsException:
            pass
        break
    yield
    await app.state.redis.close()


app = FastAPI(lifespan=lifespan)
app.include_router(auth_router)
app.include_router(hotels_router)
app.include_router(booking_router)
app.include_router(rooms_router)


@app.exception_handler(InvalidRoleException)
async def invalid_role_exception_handler(request: Request, exc: InvalidRoleException):
    return JSONResponse(status_code=status.HTTP_401_UNAUTHORIZED, content={"detail": "Invalid role"})


@app.exception_handler(TokenExpiredException)
async def token_expired_handler(request: Request, exc: TokenExpiredException):
    return JSONResponse(status_code=status.HTTP_401_UNAUTHORIZED, content={"detail": "Token expired"})


if __name__ == "__main__":
    uvicorn.run(app, host="0.0.0.0", port=8000)
