import pytest

from service.tests.services import make_signup, make_create_hotel, make_get_all_hotels, make_create_room, \
    make_book_room, make_get_concrete_hotel, make_get_all_bookings, make_cancel_booking_room


@pytest.mark.asyncio
async def test_book_room(client):
    result = await make_signup(client)
    token : str = result.json()["access_token"]
    result = await make_create_hotel(client)
    assert result.status_code == 200
    result = await make_get_all_hotels(client)
    hotel_id = result.json()[0]["id"]
    await make_create_room(client, hotel_id)
    result = await make_get_concrete_hotel(client, hotel_id)
    room_id = result.json()["rooms"][0]["id"]
    result = await make_book_room(client, room_id, token)
    assert result.status_code == 200
    result = await make_book_room(client, room_id, token)
    assert result.status_code == 409
    result = await make_get_all_bookings(client, token)
    assert result.status_code == 200
    assert result.json()[0]["room_prestige"] == "test prestige"


@pytest.mark.asyncio
async def test_cancel_booking_room(client):
    result = await make_signup(client)
    token: str = result.json()["access_token"]
    assert result.status_code == 200
    await make_create_hotel(client)
    result = await make_get_all_hotels(client)
    hotel_id = result.json()[0]["id"]
    await make_create_room(client, hotel_id)
    result = await make_get_concrete_hotel(client, hotel_id)
    room_id = result.json()["rooms"][0]["id"]
    result = await make_book_room(client, room_id, token)
    assert result.status_code == 200
    result = await make_get_all_bookings(client, token)
    assert result.status_code == 200
    booking_id = result.json()[0]["id"]
    result = await make_cancel_booking_room(client, booking_id, token)
    assert result.status_code == 200
    result = await make_get_all_bookings(client, token)
    assert result.status_code == 200
    assert result.json() == []