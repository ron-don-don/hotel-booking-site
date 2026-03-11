import uuid

import pytest
from httpx import AsyncClient


@pytest.mark.asyncio
async def test_create_hotel_as_admin(ac: AsyncClient):
    from service.tests.conftest import TEST_ADMIN_TOKEN

    headers = {"Authorization": f"Bearer {TEST_ADMIN_TOKEN}"}
    hotel_data = {
        "name": "Grand Hotel",
        "description": "Luxury stay",
        "rating": 5,
        "country": "France",
        "city": "Paris",
        "street": "Rue de Rivoli",
        "house_number": "1"
    }

    response = await ac.post("/hotels/create", json=hotel_data, headers=headers)
    assert response.status_code == status.HTTP_201_CREATED


@pytest.mark.asyncio
async def test_get_all_hotels(ac: AsyncClient):
    response = await ac.get("/hotels/view")
    assert response.status_code == 200
    assert isinstance(response.json(), list)


# tests/test_hotels_images.py
import pytest
from io import BytesIO


@pytest.mark.asyncio
async def test_hotel_image_upload_and_delete(ac, admin_headers):
    # 1. Создаем отель
    await ac.post("/hotels/create", json={
        "name": "Image Hotel", "description": "D", "rating": 5,
        "country": "RU", "city": "MSK", "street": "S", "house_number": "1"
    }, headers=admin_headers)
    hotel_id = (await ac.get("/hotels/view")).json()[0]["id"]

    # 2. Загружаем файл
    file_content = b"fake-image-binary-content"
    files = {"image": ("test.jpg", BytesIO(file_content), "image/jpeg")}
    upload_resp = await ac.post(f"/hotels/image/{hotel_id}", files=files, headers=admin_headers)
    assert upload_resp.status_code == 201

    # 3. Скачиваем файл обратно
    get_resp = await ac.get(f"/hotels/image/{hotel_id}")
    assert get_resp.status_code == 200
    assert get_resp.content == file_content

    delete_resp = await ac.delete(f"/hotels/image/{hotel_id}", headers=admin_headers)
    assert delete_resp.status_code == 200

    get_resp = await ac.get(f"/hotels/image/{hotel_id}")
    assert get_resp.status_code == 404


import pytest
from httpx import AsyncClient
from fastapi import status


@pytest.mark.asyncio
async def test_cascade_delete_hotel_to_rooms(ac: AsyncClient, admin_headers):
    # 1. Создаем отель через админ-права
    hotel_data = {
        "name": "Cascade Test Hotel",
        "description": "This hotel will be deleted",
        "rating": 5,
        "country": "Test Country",
        "city": "Test City",
        "street": "Test Street",
        "house_number": "101"
    }
    create_hotel_resp = await ac.post("/hotels/create", json=hotel_data, headers=admin_headers)
    assert create_hotel_resp.status_code == 201

    hotels_resp = await ac.get("/hotels/view")
    hotel = [h for h in hotels_resp.json() if h["name"] == "Cascade Test Hotel"][0]
    hotel_id = hotel["id"]

    room_data = {
        "number": 999,
        "prestige": "Lux",
        "fine": 1000.0,
        "is_available": True,
        "hotel_id": hotel_id
    }
    create_room_resp = await ac.post("/rooms/create", json=room_data, headers=admin_headers)
    assert create_room_resp.status_code == 201

    hotel_detail = await ac.get(f"/hotels/view/{hotel_id}")
    room_id = hotel_detail.json()["rooms_schemas"][0]["id"]

    check_room_before = await ac.get(f"/rooms/room/{room_id}")
    assert check_room_before.status_code == 200
    assert check_room_before.json()["number"] == 999

    delete_hotel_resp = await ac.delete(f"/hotels/delete/{hotel_id}", headers=admin_headers)
    assert delete_hotel_resp.status_code == 200

    check_room_after = await ac.get(f"/rooms/room/{room_id}")

    assert check_room_after.status_code == status.HTTP_404_NOT_FOUND
    assert check_room_after.json()["detail"] == "Room not found"


@pytest.mark.asyncio
async def test_create_duplicate_hotel(ac: AsyncClient, admin_headers):
    hotel_data = {
        "name": "Unique Hotel", "description": "Desc", "rating": 4,
        "country": "RU", "city": "SPB", "street": "Nevsky", "house_number": "1"
    }
    await ac.post("/hotels/create", json=hotel_data, headers=admin_headers)

    response = await ac.post("/hotels/create", json=hotel_data, headers=admin_headers)
    assert response.status_code == status.HTTP_409_CONFLICT


@pytest.mark.asyncio
async def test_update_hotel(ac: AsyncClient, admin_headers):
    await ac.post("/hotels/create", json={
        "name": "Update Hotel", "description": "Old desc", "rating": 3,
        "country": "RU", "city": "Kazan", "street": "Bauman", "house_number": "5"
    }, headers=admin_headers)

    hotels = await ac.get("/hotels/view")
    hotel_id = hotels.json()[-1]["id"]

    update_resp = await ac.patch("/hotels/update", json={
        "id": hotel_id,
        "description": "New super desc",
        "rating": 5
    }, headers=admin_headers)
    assert update_resp.status_code == 200

    check_resp = await ac.get(f"/hotels/view/{hotel_id}")
    assert check_resp.json()["description"] == "New super desc"
    assert check_resp.json()["rating"] == 5


@pytest.mark.asyncio
async def test_get_nonexistent_hotel(ac: AsyncClient):
    response = await ac.get(f"/hotels/view/{uuid.uuid4()}")
    assert response.status_code == status.HTTP_404_NOT_FOUND


@pytest.mark.asyncio
async def test_user_cannot_create_hotel(ac):
    reg = await ac.post("/auth/signup", json={"username": "normal_user", "password": "password123"})
    headers = {"Authorization": f"Bearer {reg.json()['access_token']}"}

    response = await ac.post("/hotels/create", json={
        "name": "Hack Hotel", "description": "...", "rating": 1,
        "country": "X", "city": "Y", "street": "Z", "house_number": "0"
    }, headers=headers)

    assert response.status_code == status.HTTP_401_UNAUTHORIZED
    assert response.json()["detail"] == "Invalid role"
