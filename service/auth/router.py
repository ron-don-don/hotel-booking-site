import uuid

from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy import select, insert, delete
from sqlalchemy.exc import IntegrityError
from sqlalchemy.ext.asyncio import AsyncSession
from starlette import status

from service.auth.models import Account
from service.auth.schemas import CredentialsSchema, JwtResponseSchema, TokenResponseSchema
from service.auth.services import create_access_token, verify_password, hash_password, \
    verify_user, add_token_to_blacklist, get_id_from_token
from service.core.postgresql_db import get_db
from service.core.redis_db import get_redis_db

auth_router = APIRouter(prefix="/auth", tags=["auth"])


@auth_router.post("/login")
async def login(
        credentials: CredentialsSchema,
        session: AsyncSession = Depends(get_db)):
    account_data = ((await session.execute(select(Account).where(Account.username == credentials.username)))
                    .scalars().first())

    if not account_data or not verify_password(credentials.password, account_data.password):
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED)
    return TokenResponseSchema(
        access_token=create_access_token(JwtResponseSchema(sub=account_data.id), expires_delta_minutes=10))


@auth_router.post("/signup")
async def signup(credentials: CredentialsSchema, session: AsyncSession = Depends(get_db)):
    async with session.begin():
        try:
            print(f"DEBUG: password is {credentials.password}")
            account_data: Account = (await session.execute(insert(Account).values(username=credentials.username,
                                                                                  password=hash_password(
                                                                                      credentials.password)).returning(
                Account))).scalar_one()
            return TokenResponseSchema(
                access_token=create_access_token(JwtResponseSchema(sub=account_data.id), expires_delta_minutes=10))
        except IntegrityError:
            raise HTTPException(status_code=status.HTTP_409_CONFLICT)


@auth_router.delete("/delete")
async def delete_account(token: str = Depends(verify_user), session: AsyncSession = Depends(get_db)):
    async with session.begin():
        id = get_id_from_token(token)
        if (await session.execute(delete(Account).where(Account.id == uuid.UUID(id)))).rowcount == 0:
            raise HTTPException(status_code=status.HTTP_404_NOT_FOUND)


@auth_router.post("/update")
async def update_password(password: str, token: str = Depends(verify_user),
                          session: AsyncSession = Depends(get_db)):
    async with session.begin():
        id = get_id_from_token(token)
        account_data = (await session.execute(select(Account).where(Account.id == id))).scalar_one()
        if account_data is None:
            raise HTTPException(status_code=status.HTTP_404_NOT_FOUND)
        account_data.password = hash_password(password)
        await session.flush()


@auth_router.post("/logout")
async def logout(token: str = Depends(verify_user), redis=Depends(get_redis_db)):
    await add_token_to_blacklist(token=token, redis=redis)
