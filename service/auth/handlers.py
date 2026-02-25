import uuid
from datetime import timezone, datetime

import jwt
from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy import select, insert, delete
from sqlalchemy.exc import IntegrityError
from sqlalchemy.ext.asyncio import AsyncSession
from starlette import status

from service.auth.models import Account
from service.auth.schemas import Credentials
from service.auth.services import create_access_token, verify_password, hash_password, decode_access_token, \
    verification_scheme
from service.core.config import oauth2_scheme
from service.core.postgresql_db import get_db
from service.core.redis_db import get_redis_db

auth_router = APIRouter(prefix="/auth", tags=["auth"])


@auth_router.post("/login")
async def login(
        credentials: Credentials,
        session: AsyncSession = Depends(get_db)):
    account_data = ((await session.execute(select(Account).where(Account.username == credentials.username)))
                    .scalars().first())

    if not account_data or not verify_password(credentials.password, account_data.password):
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED)
    return {"access_token": create_access_token({"sub": str(account_data.id)}, 10), "token_type": "bearer"}


@auth_router.post("/signup")
async def signup(credentials: Credentials, session: AsyncSession = Depends(get_db)):
    async with session.begin():
        try:
            print(f"DEBUG: password is {credentials.password}")
            account_data: Account = (await session.execute(insert(Account).values(username=credentials.username,
                                                                                  password=hash_password(
                                                                                      credentials.password)).returning(
                Account))).scalar_one()
            return {"access_token": create_access_token({"sub": str(account_data.id)}, 10), "token_type": "bearer"}
        except IntegrityError:
            raise HTTPException(status_code=status.HTTP_409_CONFLICT)


@auth_router.delete("/delete")
async def delete_account(token: str = Depends(verification_scheme), session: AsyncSession = Depends(get_db)):
    async with session.begin():
        try:
            id = decode_access_token(token)["sub"]
        except (jwt.ExpiredSignatureError, jwt.InvalidTokenError):
            raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED)
        if (await session.execute(delete(Account).where(Account.id == uuid.UUID(id)))).rowcount == 0:
            raise HTTPException(status_code=status.HTTP_404_NOT_FOUND)


@auth_router.post("/update")
async def update_password(password: str, token: str = Depends(verification_scheme),
                          session: AsyncSession = Depends(get_db)):
    async with session.begin():
        try:
            id = decode_access_token(token)["sub"]
            account_data = (await session.execute(select(Account).where(Account.id == id))).scalar_one()
            account_data.password = hash_password(password)
            await session.flush()
        except (jwt.ExpiredSignatureError, jwt.InvalidTokenError):
            raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED)
        except IntegrityError:
            raise HTTPException(status_code=status.HTTP_404_NOT_FOUND)


@auth_router.post("/logout")
async def logout(token: str = Depends(verification_scheme), redis=Depends(get_redis_db)):
    try:
        exp_date = datetime.fromtimestamp(decode_access_token(token)["exp"], timezone.utc)
    except (jwt.ExpiredSignatureError, jwt.InvalidTokenError):
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED)
    await redis.set(name=f"token:{token}", value="", ex=int((exp_date - datetime.now(timezone.utc)).total_seconds()))
