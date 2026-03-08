import pytest
import uuid
from httpx import AsyncClient
from starlette import status
from service.tests.conftest import TEST_ADMIN_TOKEN


@pytest.mark.asyncio
async def test_room_lifecycle(ac: AsyncClient):
    # 1. Сначала создаем отель, так как комната привязана к нему (FK)
    admin_headers = {"Authorization": f"Bearer {TEST_ADMIN_TOKEN}"}
    hotel_resp = await ac.post("/hotels/create", json={
        "name": "Test Hotel for Rooms",
        "description": "Description",
        "rating": 5,
        "country": "Russia",
        "city": "Moscow",
        "street": "Arbat",
        "house_number": "10"
    }, headers=admin_headers)

    # Получаем ID отеля (в реальном коде лучше через GET /view)
    all_hotels = await ac.get("/hotels/view")
    hotel_id = all_hotels.json()[0]["id"]

    # 2. Создание комнаты [cite: 3]
    room_data = {
        "number": 101,
        "prestige": "Lux",
        "fine": 5000.0,
        "is_available": True,
        "hotel_id": hotel_id
    }
    create_resp = await ac.post("/rooms/create", json=room_data, headers=admin_headers)
    assert create_resp.status_code == status.HTTP_201_CREATED

    # 3. Попытка создания дубликата (должна быть ошибка 409)
    duplicate_resp = await ac.post("/rooms/create", json=room_data, headers=admin_headers)
    assert duplicate_resp.status_code == status.HTTP_409_CONFLICT

    # 4. Обновление комнаты [cite: 3, 8]
    # Сначала найдем ID созданной комнаты через информацию об отеле [cite: 14]
    hotel_info = await ac.get(f"/hotels/view/{hotel_id}")
    room_id = hotel_info.json()["rooms_schemas"][0]["id"]

    update_data = {
        "id": room_id,
        "prestige": "Presidential",
        "fine": 9999.9,
        "is_available": False
    }
    update_resp = await ac.patch("/rooms/update", json=update_data, headers=admin_headers)
    assert update_resp.status_code == 200

    # 5. Удаление комнаты [cite: 4]
    delete_resp = await ac.delete(f"/rooms/delete/{room_id}", headers=admin_headers)
    assert delete_resp.status_code == 200

    # 6. Проверка, что комната удалена (404 при попытке обновить) [cite: 3]
    fail_update = await ac.patch("/rooms/update", json=update_data, headers=admin_headers)
    assert fail_update.status_code == status.HTTP_404_NOT_FOUND