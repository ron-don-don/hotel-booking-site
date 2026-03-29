import uuid
from datetime import timedelta, datetime, timezone

import jwt
from fastapi import Depends

from redis.asyncio import Redis
from sqlalchemy import select, insert, delete
from sqlalchemy.exc import IntegrityError
from sqlalchemy.ext.asyncio import AsyncSession

from service.auth.models import Account, AdminAccount
from service.auth.schemas import JwtResponseSchema, CredentialsSchema
from service.core.config import pwd_context, SECRET_KEY, ALGORITHM, TOKEN_EXP_TIME
from service.core.exceptions import InvalidCredentialsException, UserAlreadyExistsException, UserNotFoundException
from service.core.postgresql_db import get_db
from service.core.redis_db import get_redis_db

from service.core.utils import decode_access_token, get_id_from_token


def get_simple_auth_service(session: AsyncSession = Depends(get_db)):
    return AuthService(session=session)


def get_logout_auth_service(redis: Redis = Depends(get_redis_db)):
    return AuthService(redis=redis)


class AuthService:
    def __init__(self, session: AsyncSession = None, redis: Redis = None):
        self.session = session
        self.redis_session = redis

    @staticmethod
    def __create_access_token(jwt_info: JwtResponseSchema, expires_delta_minutes: float) -> str:
        jwt_info.exp = datetime.now() + timedelta(minutes=expires_delta_minutes)
        payload = jwt_info.model_dump(mode="json")
        payload["exp"] = int(jwt_info.exp.timestamp())
        return jwt.encode(payload, key=SECRET_KEY, algorithm=ALGORITHM)

    @staticmethod
    def __hash_password(password: str) -> str:
        return pwd_context.hash(password)

    @staticmethod
    def __verify_password(plain_password: str, hashed_password: str) -> bool:
        return pwd_context.verify(plain_password, hashed_password)

    async def login(self, username: str, password: str) -> str:
        account_data: Account = ((await self.session.execute(select(Account).where(Account.username == username)))
                                 .scalars().first())

        if not account_data or not self.__verify_password(password, account_data.password):
            raise InvalidCredentialsException()
        return self.__create_access_token(JwtResponseSchema(sub=account_data.id, role="ROLE_USER"),
                                          expires_delta_minutes=TOKEN_EXP_TIME)

    async def signup(self, username: str, password: str) -> str:
        async with self.session.begin():
            try:
                account_data: Account = (await self.session.execute(insert(Account).values(username=username,
                                                                                           password=self.__hash_password(
                                                                                               password)).returning(
                    Account))).scalar_one()

                await self.session.flush()
                return self.__create_access_token(JwtResponseSchema(sub=account_data.id, role="ROLE_USER"),
                                                  expires_delta_minutes=TOKEN_EXP_TIME)
            except IntegrityError:
                raise UserAlreadyExistsException

    async def logout(self, token: str) -> None:
        exp_date = datetime.fromtimestamp(decode_access_token(token)["exp"], timezone.utc)
        await self.redis_session.set(name=f"token:{token}", value="",
                                     ex=int((exp_date - datetime.now(timezone.utc)).total_seconds()))

    async def delete(self, token: str) -> None:
        id = get_id_from_token(token)
        async with self.session.begin():
            if (await self.session.execute(delete(Account).where(Account.id == uuid.UUID(id)))).rowcount == 0:
                raise UserNotFoundException()

    async def change_password(self, token: str, new_password: str) -> None:
        id = uuid.UUID(get_id_from_token(token))
        async with self.session.begin():
            account_data = await self.session.get(Account, id)
            if account_data is None:
                raise UserNotFoundException()
            account_data.password = self.__hash_password(new_password)

    async def login_admin(self, username: str, password: str) -> str:
        admin : AdminAccount = (await self.session.execute(
            select(AdminAccount).where(AdminAccount.username == username))).scalar_one_or_none()
        if not admin or not self.__verify_password(password, admin.password):
            raise InvalidCredentialsException()
        return self.__create_access_token(JwtResponseSchema(sub=admin.id, role="ROLE_ADMIN"),
                                          expires_delta_minutes=TOKEN_EXP_TIME * 3)


    async def signup_admin(self, username: str, password: str) -> None:
        async with self.session.begin():
            try:
                self.session.add(AdminAccount(username=username, password=self.__hash_password(password)))
                await self.session.flush()
            except IntegrityError:
                raise UserAlreadyExistsException()


    @staticmethod
    def get_admin_token() -> str:
        return AuthService.__create_access_token(JwtResponseSchema(sub=uuid.uuid4(), role="ROLE_ADMIN"), 999999)
