import uuid
from datetime import timedelta, datetime

import pytest
from httpx import AsyncClient
from starlette import status

from service.tests.conftest import TEST_ADMIN_TOKEN


@pytest.mark.asyncio
async def test_book_room_too_short(ac: AsyncClient):
    reg = await ac.post("/auth/signup", json={"username": "booker", "password": "password"})
    token = reg.json()["access_token"]
    headers = {"Authorization": f"Bearer {token}"}

    import uuid
    from datetime import datetime, timedelta

    booking_data = {
        "room_id": str(uuid.uuid4()),
        "check_in": (datetime.now() + timedelta(hours=24)).isoformat(),
        "check_out": (datetime.now() + timedelta(hours=24) + timedelta(minutes=5)).isoformat()
    }

    response = await ac.post("/bookings/book", json=booking_data, headers=headers)
    assert response.status_code == 409
    assert response.json()["detail"] == "Booking is too short"


@pytest.mark.asyncio
async def test_booking_overlap_prevention(ac, admin_headers):
    hotel_resp = await ac.post("/hotels/create", json={
        "name": "Booking Hotel", "description": "D", "rating": 5,
        "country": "RU", "city": "MSK", "street": "S", "house_number": "1"
    }, headers=admin_headers)
    hotels = await ac.get("/hotels/view")
    hotel_id = hotels.json()[0]["id"]

    room_resp = await ac.post("/rooms/create", json={
        "number": 777, "prestige": "Lux", "fine": 1000, "is_available": True, "hotel_id": hotel_id
    }, headers=admin_headers)

    hotel_info = await ac.get(f"/hotels/view/{hotel_id}")
    room_id = hotel_info.json()["rooms_schemas"][0]["id"]

    reg = await ac.post("/auth/signup", json={"username": "user1", "password": "password123"})
    user_headers = {"Authorization": f"Bearer {reg.json()['access_token']}"}

    base_time = datetime.now()
    await ac.post("/bookings/book", json={
        "room_id": room_id,
        "check_in": (base_time + timedelta(days=1)).isoformat(),
        "check_out": (base_time + timedelta(days=3)).isoformat()
    }, headers=user_headers)

    reg2 = await ac.post("/auth/signup", json={"username": "user2", "password": "password123"})
    user2_headers = {"Authorization": f"Bearer {reg2.json()['access_token']}"}

    overlap_resp = await ac.post("/bookings/book", json={
        "room_id": room_id,
        "check_in": (base_time + timedelta(days=2)).isoformat(),
        "check_out": (base_time + timedelta(days=4)).isoformat()
    }, headers=user2_headers)

    assert overlap_resp.status_code == status.HTTP_409_CONFLICT
    assert overlap_resp.json()["detail"] == "Booking is not available"


@pytest.mark.asyncio
async def test_successful_booking_and_cancellation(ac: AsyncClient, admin_headers):
    await ac.post("/hotels/create", json={
        "name": "Success Booking Hotel", "description": "D", "rating": 5,
        "country": "RU", "city": "EKB", "street": "Lenina", "house_number": "1"
    }, headers=admin_headers)
    hotels = await ac.get("/hotels/view")
    hotel_id = hotels.json()[-1]["id"]

    await ac.post("/rooms/create", json={
        "number": 888, "prestige": "Standard", "fine": 2000, "is_available": True, "hotel_id": hotel_id
    }, headers=admin_headers)

    hotel_info = await ac.get(f"/hotels/view/{hotel_id}")
    room_id = hotel_info.json()["rooms_schemas"][0]["id"]

    reg = await ac.post("/auth/signup", json={"username": "booker_success", "password": "password123"})
    user_headers = {"Authorization": f"Bearer {reg.json()['access_token']}"}

    base_time = datetime.now()
    book_resp = await ac.post("/bookings/book", json={
        "room_id": room_id,
        "check_in": (base_time + timedelta(days=10)).isoformat(),
        "check_out": (base_time + timedelta(days=15)).isoformat()
    }, headers=user_headers)

    assert book_resp.status_code == 201

    cancel_resp = await ac.delete(f"/bookings/cancel/{uuid.uuid4()}", headers=user_headers)
    assert cancel_resp.status_code == status.HTTP_404_NOT_FOUND


@pytest.mark.asyncio
async def test_user_cannot_cancel_nonexistent_booking(ac: AsyncClient):
    reg = await ac.post("/auth/signup", json={"username": "unlucky_booker", "password": "password"})
    headers = {"Authorization": f"Bearer {reg.json()['access_token']}"}

    response = await ac.delete(f"/bookings/cancel/{uuid.uuid4()}", headers=headers)
    assert response.status_code == status.HTTP_404_NOT_FOUND


@pytest.mark.asyncio
async def test_cascade_delete_account_to_bookings(ac: AsyncClient):
    admin_headers = {"Authorization": f"Bearer {TEST_ADMIN_TOKEN}"}

    hotel_resp = await ac.post("/hotels/create", json={
        "name": "Cascade User Hotel", "description": "D", "rating": 5,
        "country": "RU", "city": "MSK", "street": "S", "house_number": "1"
    }, headers=admin_headers)

    hotels = await ac.get("/hotels/view")
    hotel_id = hotels.json()[-1]["id"]

    await ac.post("/rooms/create", json={
        "number": 777, "prestige": "Standard", "fine": 500,
        "is_available": True, "hotel_id": hotel_id
    }, headers=admin_headers)

    hotel_info = await ac.get(f"/hotels/view/{hotel_id}")
    room_id = hotel_info.json()["rooms_schemas"][0]["id"]

    user_data = {"username": "cascade_user", "password": "password123"}
    reg_resp = await ac.post("/auth/signup", json=user_data)
    token = reg_resp.json()["access_token"]
    user_headers = {"Authorization": f"Bearer {token}"}

    check_in = (datetime.now() + timedelta(days=2)).date().isoformat()
    check_out = (datetime.now() + timedelta(days=7)).date().isoformat()

    await ac.post("/bookings/book", json={
        "room_id": room_id,
        "check_in": check_in,
        "check_out": check_out
    }, headers=user_headers)

    room_before = await ac.get(f"/rooms/room/{room_id}")
    assert len(room_before.json().get("booking_dates", [])) > 0

    delete_user_resp = await ac.delete("/auth/delete", headers=user_headers)
    assert delete_user_resp.status_code == 200

    room_after = await ac.get(f"/rooms/room/{room_id}")

    assert room_after.status_code == 200
    assert room_after.json()["booking_dates"] == []


@pytest.mark.asyncio
async def test_get_all_account_bookings_data(ac: AsyncClient, admin_headers):
    hotel_name = f"New Hotel {uuid.uuid4()}"
    await ac.post("/hotels/create", json={
        "name": hotel_name, "description": "D", "rating": 5,
        "country": "RU", "city": "MSK", "street": "S", "house_number": "1"
    }, headers=admin_headers)

    hotels = (await ac.get("/hotels/view")).json()
    hotel_id = next(h["id"] for h in hotels if h["name"] == hotel_name)

    await ac.post("/rooms/create", json={
        "number": 999, "prestige": "Lux", "fine": 1000, "is_available": True, "hotel_id": hotel_id
    }, headers=admin_headers)

    hotel_info = (await ac.get(f"/hotels/view/{hotel_id}")).json()
    room_id = hotel_info["rooms_schemas"][0]["id"]

    user_resp = await ac.post("/auth/signup", json={"username": f"user_{uuid.uuid4()}", "password": "password123"})
    user_headers = {"Authorization": f"Bearer {user_resp.json()['access_token']}"}

    await ac.post("/bookings/book", json={
        "room_id": room_id,
        "check_in": (datetime.now() + timedelta(days=1)).isoformat(),
        "check_out": (datetime.now() + timedelta(days=5)).isoformat()
    }, headers=user_headers)

    response = await ac.get("/bookings/all", headers=user_headers)
    assert response.status_code == 200
    booking = response.json()[0]

    assert booking["room_number"] == 999
    assert booking["hotel_name"] == hotel_name
    assert booking["room_prestige"] == "Lux"
