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
    # Сначала регистрируем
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
    # Регистрируем и логинимся
    reg = await ac.post("/auth/signup", json={"username": "out", "password": "password"})
    token = reg.json()["access_token"]

    # Выходим
    headers = {"Authorization": f"Bearer {token}"}
    response = await ac.post("/auth/logout", headers=headers)
    assert response.status_code == 200


@pytest.mark.asyncio
async def test_user_cannot_create_hotel(ac):
    # Регистрируемся как обычный пользователь
    reg = await ac.post("/auth/signup", json={"username": "normal_user", "password": "password123"})
    headers = {"Authorization": f"Bearer {reg.json()['access_token']}"}

    response = await ac.post("/hotels/create", json={
        "name": "Hack Hotel", "description": "...", "rating": 1,
        "country": "X", "city": "Y", "street": "Z", "house_number": "0"
    }, headers=headers)

    # Должен быть 401 Unauthorized или 403 Forbidden в зависимости от вашей реализации verify_admin
    assert response.status_code == status.HTTP_401_UNAUTHORIZED
    assert response.json()["detail"] == "Invalid role"