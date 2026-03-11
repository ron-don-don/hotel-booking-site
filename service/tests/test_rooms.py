import uuid

import pytest
from httpx import AsyncClient
from starlette import status
from service.tests.conftest import TEST_ADMIN_TOKEN


@pytest.mark.asyncio
async def test_room_lifecycle(ac: AsyncClient):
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

    all_hotels = await ac.get("/hotels/view")
    hotel_id = all_hotels.json()[0]["id"]

    room_data = {
        "number": 101,
        "prestige": "Lux",
        "fine": 5000.0,
        "is_available": True,
        "hotel_id": hotel_id
    }
    create_resp = await ac.post("/rooms/create", json=room_data, headers=admin_headers)
    assert create_resp.status_code == status.HTTP_201_CREATED

    duplicate_resp = await ac.post("/rooms/create", json=room_data, headers=admin_headers)
    assert duplicate_resp.status_code == status.HTTP_409_CONFLICT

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

    delete_resp = await ac.delete(f"/rooms/delete/{room_id}", headers=admin_headers)
    assert delete_resp.status_code == 200

    fail_update = await ac.patch("/rooms/update", json=update_data, headers=admin_headers)
    assert fail_update.status_code == status.HTTP_404_NOT_FOUND


@pytest.mark.asyncio
async def test_update_nonexistent_room(ac: AsyncClient):
    from service.tests.conftest import TEST_ADMIN_TOKEN
    admin_headers = {"Authorization": f"Bearer {TEST_ADMIN_TOKEN}"}

    update_data = {
        "id": str(uuid.uuid4()),
        "prestige": "Standard",
        "fine": 100.0,
        "is_available": True
    }
    response = await ac.patch("/rooms/update", json=update_data, headers=admin_headers)
    assert response.status_code == status.HTTP_404_NOT_FOUND


@pytest.mark.asyncio
async def test_delete_nonexistent_room(ac: AsyncClient):
    from service.tests.conftest import TEST_ADMIN_TOKEN
    admin_headers = {"Authorization": f"Bearer {TEST_ADMIN_TOKEN}"}

    response = await ac.delete(f"/rooms/delete/{uuid.uuid4()}", headers=admin_headers)
    assert response.status_code == status.HTTP_404_NOT_FOUND
