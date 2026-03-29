from fastapi import APIRouter, Depends, HTTPException
from starlette import status

from service.auth.schemas import CredentialsSchema, TokenResponseSchema, ChangePasswordSchema
from service.auth.services import AuthService, get_simple_auth_service, get_logout_auth_service
from service.core.exceptions import InvalidCredentialsException, UserAlreadyExistsException, UserNotFoundException
from service.core.utils import verify_user

auth_router = APIRouter(prefix="/auth", tags=["auth"])


@auth_router.post("/login")
async def login(
        credentials: CredentialsSchema,
        auth_service: AuthService = Depends(get_simple_auth_service)):
    try:
        token: str = await auth_service.login(**credentials.model_dump())
        return TokenResponseSchema(access_token=token)
    except InvalidCredentialsException:
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="Incorrect username or password")


@auth_router.post("/signup", status_code=status.HTTP_201_CREATED)
async def signup(credentials: CredentialsSchema, auth_service: AuthService = Depends(get_simple_auth_service)):
    try:
        token = await auth_service.signup(**credentials.model_dump())
        return TokenResponseSchema(access_token=token)
    except UserAlreadyExistsException:
        raise HTTPException(status_code=status.HTTP_409_CONFLICT, detail="User already exists")


@auth_router.delete("/delete")
async def delete_account(token: str = Depends(verify_user),
                         auth_service: AuthService = Depends(get_simple_auth_service)):
    try:
        await auth_service.delete(token)
    except UserNotFoundException:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="User not found")


@auth_router.patch("/change_password")
async def change_password(data: ChangePasswordSchema, token: str = Depends(verify_user),
                          auth_service: AuthService = Depends(get_simple_auth_service)):
    try:
        await auth_service.change_password(token, new_password=data.password)
    except UserNotFoundException:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="User not found")


@auth_router.post("/logout")
async def logout(token: str = Depends(verify_user), auth_service: AuthService = Depends(get_logout_auth_service)):
    try:
        await auth_service.logout(token)
    except:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="User not found")


@auth_router.post("/admin/login")
async def admin_login(credentials: CredentialsSchema, auth_service: AuthService = Depends(get_simple_auth_service)):
    try:
        token: str = await auth_service.login_admin(**credentials.model_dump())
        return TokenResponseSchema(access_token=token)
    except InvalidCredentialsException:
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="Incorrect admin username or password")