import uuid
from datetime import datetime

from pydantic import BaseModel, Field


class CredentialsSchema(BaseModel):
    username: str = Field(min_length=3, max_length=50)
    password: str = Field(min_length=6, max_length=50)


class JwtResponseSchema(BaseModel):
    sub: uuid.UUID
    role: str = Field(default="ROLE_USER")
    exp: datetime = None


class TokenResponseSchema(BaseModel):
    access_token: str
    token_type: str = Field(default="bearer")

class ChangePasswordSchema(BaseModel):
    password: str = Field(min_length=6, max_length=50)