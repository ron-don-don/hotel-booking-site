from typing import Any

import jwt
from fastapi import Depends
from fastapi.security import HTTPAuthorizationCredentials
from pydantic import BaseModel

from service.core.config import SECRET_KEY, ALGORITHM, security
from service.core.exceptions import TokenExpiredException, InvalidRoleException
from service.core.redis_db import get_redis_db


def get_id_from_token(token: str) -> str:
    return decode_access_token(token)["sub"]


def decode_access_token(access_token: str):
    return jwt.decode(access_token, key=SECRET_KEY, algorithms=[ALGORITHM])


async def verify_user(token: HTTPAuthorizationCredentials = Depends(security), redis=Depends(get_redis_db)):
    try:
        decoded_token = decode_access_token(token.credentials)
    except (jwt.ExpiredSignatureError, jwt.InvalidTokenError):
        raise TokenExpiredException()
    if decoded_token["role"] != "ROLE_USER":
        raise InvalidRoleException()
    if (await redis.get(f"token:{token.credentials}")) is None:
        return token.credentials
    else:
        raise TokenExpiredException()


def verify_admin(token: HTTPAuthorizationCredentials = Depends(security)):
    try:
        decoded_token = decode_access_token(token.credentials)
    except (jwt.ExpiredSignatureError, jwt.InvalidTokenError):
        raise TokenExpiredException()
    if decoded_token["role"] != "ROLE_ADMIN":
        raise InvalidRoleException()
    return decoded_token


def dump_model(source: BaseModel, destination: Any):
    for field_name, field_value in source.model_dump().items():
        setattr(destination, field_name, field_value)
