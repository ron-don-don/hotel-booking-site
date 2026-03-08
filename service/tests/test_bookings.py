from datetime import timedelta, datetime

import pytest
from httpx import AsyncClient
from starlette import status


@pytest.mark.asyncio
async def test_book_room_too_short(ac: AsyncClient):
    # Получаем токен пользователя
    reg = await ac.post("/auth/signup", json={"username": "booker", "password": "password"})
    token = reg.json()["access_token"]
    headers = {"Authorization": f"Bearer {token}"}

    import uuid
    from datetime import datetime, timedelta

    # Бронирование на слишком короткий срок (меньше ALLOWED_DELTA_HOURS * 6)
    booking_data = {
        "room_id": str(uuid.uuid4()),
        "check_in": datetime.now().isoformat(),
        "check_out": (datetime.now() + timedelta(minutes=5)).isoformat()
    }

    response = await ac.post("/bookings/book", json=booking_data, headers=headers)
    # Ожидаем 409 Conflict из-за BookingIsTooShortException
    assert response.status_code == 409
    assert response.json()["detail"] == "Booking is too short"


@pytest.mark.asyncio
async def test_booking_overlap_prevention(ac, admin_headers):
    # 1. Создаем отель и комнату
    hotel_resp = await ac.post("/hotels/create", json={
        "name": "Booking Hotel", "description": "D", "rating": 5,
        "country": "RU", "city": "MSK", "street": "S", "house_number": "1"
    }, headers=admin_headers)
    hotels = await ac.get("/hotels/view")
    hotel_id = hotels.json()[0]["id"]

    room_resp = await ac.post("/rooms/create", json={
        "number": 777, "prestige": "Lux", "fine": 1000, "is_available": True, "hotel_id": hotel_id
    }, headers=admin_headers)

    # Получаем id комнаты через инфо об отеле
    hotel_info = await ac.get(f"/hotels/view/{hotel_id}")
    room_id = hotel_info.json()["rooms_schemas"][0]["id"]

    # 2. Регистрируем пользователя и делаем первое бронирование
    reg = await ac.post("/auth/signup", json={"username": "user1", "password": "password123"})
    user_headers = {"Authorization": f"Bearer {reg.json()['access_token']}"}

    base_time = datetime.now()
    await ac.post("/bookings/book", json={
        "room_id": room_id,
        "check_in": (base_time + timedelta(days=1)).isoformat(),
        "check_out": (base_time + timedelta(days=3)).isoformat()
    }, headers=user_headers)

    # 3. Пытаемся забронировать те же даты другим пользователем
    reg2 = await ac.post("/auth/signup", json={"username": "user2", "password": "password123"})
    user2_headers = {"Authorization": f"Bearer {reg2.json()['access_token']}"}

    overlap_resp = await ac.post("/bookings/book", json={
        "room_id": room_id,
        "check_in": (base_time + timedelta(days=2)).isoformat(),
        "check_out": (base_time + timedelta(days=4)).isoformat()
    }, headers=user2_headers)

    assert overlap_resp.status_code == status.HTTP_409_CONFLICT
    assert overlap_resp.json()["detail"] == "Booking is not available"