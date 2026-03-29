import pytest
from httpx import AsyncClient
from starlette import status


@pytest.mark.asyncio
async def test_signup_success(ac: AsyncClient):
    response = await ac.post("/auth/signup", json={
        "username": "testuser",
        "password": "testpassword123"
    })
    assert response.status_code == status.HTTP_201_CREATED
    assert "access_token" in response.json()


@pytest.mark.asyncio
async def test_login_success(ac: AsyncClient):
    await ac.post("/auth/signup", json={
        "username": "loginuser",
        "password": "password123"
    })
    # Пробуем войти
    response = await ac.post("/auth/login", json={
        "username": "loginuser",
        "password": "password123"
    })
    assert response.status_code == 200
    assert "access_token" in response.json()


@pytest.mark.asyncio
async def test_logout(ac: AsyncClient):
    reg = await ac.post("/auth/signup", json={"username": "out", "password": "password"})
    token = reg.json()["access_token"]

    headers = {"Authorization": f"Bearer {token}"}
    response = await ac.post("/auth/logout", headers=headers)
    assert response.status_code == 200




@pytest.mark.asyncio
async def test_signup_duplicate_user(ac: AsyncClient):
    await ac.post("/auth/signup", json={"username": "duplicate_user", "password": "password123"})

    response = await ac.post("/auth/signup", json={"username": "duplicate_user", "password": "newpassword456"})
    assert response.status_code == status.HTTP_409_CONFLICT
    assert response.json()["detail"] == "User already exists"


@pytest.mark.asyncio
async def test_login_invalid_credentials(ac: AsyncClient):
    response = await ac.post("/auth/login", json={"username": "not_exist", "password": "wrongpassword"})
    assert response.status_code == status.HTTP_401_UNAUTHORIZED


@pytest.mark.asyncio
async def test_change_password(ac: AsyncClient):
    reg = await ac.post("/auth/signup", json={"username": "pass_changer", "password": "old_password"})
    token = reg.json()["access_token"]
    headers = {"Authorization": f"Bearer {token}"}

    change_resp = await ac.patch(
        "/auth/change_password",
        json={"password": "new_password"},
        headers=headers
    )
    assert change_resp.status_code == 200

    login_resp = await ac.post("/auth/login", json={"username": "pass_changer", "password": "new_password"})
    assert login_resp.status_code == 200
    assert "access_token" in login_resp.json()



@pytest.mark.asyncio
async def test_token_blacklisting_after_logout(ac: AsyncClient):
    user_data = {"username": "logout_test", "password": "password123"}
    await ac.post("/auth/signup", json=user_data)
    login_resp = await ac.post("/auth/login", json=user_data)
    token = login_resp.json()["access_token"]
    headers = {"Authorization": f"Bearer {token}"}

    check_auth = await ac.patch("/auth/change_password", json={"password": "newpassword123"}, headers=headers)
    assert check_auth.status_code == 200

    logout_resp = await ac.post("/auth/logout", headers=headers)
    assert logout_resp.status_code == 200

    retry_resp = await ac.post("/auth/logout", headers=headers)
    assert retry_resp.status_code == status.HTTP_401_UNAUTHORIZED
    assert retry_resp.json()["detail"] == "Token expired"


@pytest.mark.asyncio
async def test_delete_account_and_access_denied(ac: AsyncClient):

    user_data = {"username": "delete_me", "password": "password123"}
    reg_resp = await ac.post("/auth/signup", json=user_data)
    token = reg_resp.json()["access_token"]
    headers = {"Authorization": f"Bearer {token}"}

    delete_resp = await ac.delete("/auth/delete", headers=headers)
    assert delete_resp.status_code == 200

    retry_delete = await ac.delete("/auth/delete", headers=headers)
    assert retry_delete.status_code == status.HTTP_404_NOT_FOUND
    assert retry_delete.json()["detail"] == "User not found"



@pytest.mark.asyncio
async def test_admin_login_invalid_credentials(ac: AsyncClient):

    invalid_credentials = {
        "username": "wrong_admin",
        "password": "wrong_password"
    }

    response = await ac.post("/auth/admin/login", json=invalid_credentials)

    assert response.status_code == status.HTTP_401_UNAUTHORIZED
    assert response.json()["detail"] == "Incorrect admin username or password"