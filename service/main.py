import uvicorn
from fastapi import FastAPI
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
from service.core.exceptions import InvalidRoleException, TokenExpiredException
from service.hotels.router import hotels_router
from service.rooms.router import rooms_router

app = FastAPI()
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
    print("ADMIN TOKEN: ", AuthService.get_admin_token(), flush=True)
    uvicorn.run(app, host="0.0.0.0", port=8000)

