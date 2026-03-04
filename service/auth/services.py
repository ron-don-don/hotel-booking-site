from datetime import timedelta, datetime, timezone

import jwt
from authx import AuthX
from fastapi import Depends, HTTPException
from redis.asyncio import Redis
from starlette import status

from service.auth.schemas import JwtResponseSchema
from service.core.config import pwd_context, SECRET_KEY, ALGORITHM, oauth2_scheme
from service.core.redis_db import get_redis_db

def hash_password(password: str) -> str:
    return pwd_context.hash(password)


def verify_password(plain_password: str, hashed_password: str) -> bool:
    return pwd_context.verify(plain_password, hashed_password)


def create_access_token(jwt_info: JwtResponseSchema, expires_delta_minutes: float):
    jwt_info.exp = datetime.now() + timedelta(minutes=expires_delta_minutes)
    payload = jwt_info.model_dump(mode="json")
    payload["exp"] = int(jwt_info.exp.timestamp())
    return jwt.encode(payload, key=SECRET_KEY, algorithm=ALGORITHM)


def decode_access_token(access_token: str):
    return jwt.decode(access_token, key=SECRET_KEY, algorithms=[ALGORITHM])


async def verify_user(token: str = Depends(oauth2_scheme), redis=Depends(get_redis_db)):
    try:
        decoded_token = decode_access_token(token)
    except (jwt.ExpiredSignatureError, jwt.InvalidTokenError):
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED)
    if decoded_token["role"] != "ROLE_USER":
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED)
    if (await redis.get(f"token:{token}")) is None:
        return token
    else:
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED)


def verify_admin(token: str = Depends(oauth2_scheme)):
    if decode_access_token(token)["role"] != "ROLE_ADMIN":
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED)


async def add_token_to_blacklist(token: str, redis : Redis):
    exp_date = datetime.fromtimestamp(decode_access_token(token)["exp"], timezone.utc)
    await redis.set(name=f"token:{token}", value="", ex=int((exp_date - datetime.now(timezone.utc)).total_seconds()))


def get_id_from_token(token: str):
    return decode_access_token(token)["sub"]