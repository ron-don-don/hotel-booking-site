import pytest
from httpx import AsyncClient
from starlette import status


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
async def test_hotel_image_upload_and_get(ac, admin_headers):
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


@pytest.mark.asyncio
async def test_cascade_delete_hotel(ac, admin_headers):
    # 1. Создаем отель с реальными данными
    hotel_payload = {
        "name": "Cascade Hotel",
        "description": "Delete me",
        "rating": 5,
        "country": "TestCountry",
        "city": "TestCity",
        "street": "TestStreet",
        "house_number": "123"
    }
    await ac.post("/hotels/create", json=hotel_payload, headers=admin_headers)

    # 2. Получаем ID созданного отеля
    hotels_list = await ac.get("/hotels/view")
    hotel_id = hotels_list.json()[0]["id"]

    # 3. Создаем комнату в этом отеле
    room_payload = {
        "number": 999,
        "prestige": "Standard",
        "fine": 500.0,
        "is_available": True,
        "hotel_id": hotel_id
    }
    await ac.post("/rooms/create", json=room_payload, headers=admin_headers)

    # 4. Удаляем отель
    delete_resp = await ac.delete(f"/hotels/delete/{hotel_id}", headers=admin_headers)
    assert delete_resp.status_code == 200

    # 5. Проверяем, что отель удален
    check_hotel = await ac.get(f"/hotels/view/{hotel_id}")
    assert check_hotel.status_code == 404