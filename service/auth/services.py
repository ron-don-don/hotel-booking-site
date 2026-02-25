from datetime import timedelta, datetime, timezone

import jwt
from fastapi import Depends, HTTPException
from starlette import status

from service.core.config import pwd_context, SECRET_KEY, ALGORITHM, oauth2_scheme
from service.core.redis_db import get_redis_db


def hash_password(password: str) -> str:
    return pwd_context.hash(password)


def verify_password(plain_password: str, hashed_password: str) -> bool:
    return pwd_context.verify(plain_password, hashed_password)


def create_access_token(data: dict, expires_delta_minutes: float):
    to_encode = data.copy()
    to_encode.update({"exp": datetime.now(timezone.utc) + timedelta(minutes=expires_delta_minutes)})
    return jwt.encode(to_encode, key=SECRET_KEY, algorithm=ALGORITHM)


def decode_access_token(access_token: str):
    return jwt.decode(access_token, key=SECRET_KEY, algorithms=[ALGORITHM])

async def verification_scheme(token: str = Depends(oauth2_scheme), redis = Depends(get_redis_db)):
    if (await redis.get(f"token:{token}")) is None:
        return token
    else:
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED)