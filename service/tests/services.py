import uuid
from datetime import datetime, timedelta

from service.auth.schemas import JwtResponseSchema
from service.auth.services import create_access_token
from service.bookings.schemas import BookingRequestSchema
from service.hotels.schemas import HotelCreateRequest, HotelUpdateRequest, RoomCreateSchema, RoomUpdateSchema

TEST_ADMIN_TOKEN = create_access_token(JwtResponseSchema(sub=uuid.uuid4(), role="ROLE_ADMIN"), 999999999)


async def make_signup(client, username="test", password="test password"):
    return await client.post("/auth/signup", json={"username": username, "password": password})


async def make_login(client, username="test", password="test password"):
    return await client.post("/auth/login", json={"username": username, "password": password})


async def make_delete(client, token):
    return await client.delete("/auth/delete", headers={"Authorization": f"Bearer {token}"})


async def make_logout(client, token):
    return await client.post("/auth/logout", headers={"Authorization": f"Bearer {token}"})


async def make_create_hotel(client,
                            name: str = "test hotel",
                            description: str = "test hotel description",
                            rating: int = 4,
                            country: str = "test country",
                            city: str = "test city",
                            street: str = "test street",
                            house_number: str = "12/3f"):
    h_request = HotelCreateRequest(
        name=name,
        description=description,
        rating=rating,
        country=country,
        city=city,
        street=street,
        house_number=house_number)

    return await client.post("/hotels/create", json=h_request.model_dump(),
                             headers={"Authorization": f"Bearer {TEST_ADMIN_TOKEN}"})


async def make_update_hotel(client, hotel_id):
    h_request = HotelUpdateRequest(id=hotel_id, description="test hotel description", rating=2)
    return await client.patch("/hotels/update", json=h_request.model_dump(mode="json"),
                              headers={"Authorization": f"Bearer {TEST_ADMIN_TOKEN}"})


async def make_get_concrete_hotel(client, hotel_id: uuid.UUID):
    return await client.get(f"/hotels/get_concrete/{hotel_id}")


async def make_get_all_hotels(client):
    return await client.get("/hotels/get_all")


async def make_create_room(client, hotel_id, number=104, prestige="test prestige", fine=10.5):
    r_request = RoomCreateSchema(
        hotel_id=hotel_id,
        number=number,
        prestige=prestige,
        fine=fine
    )
    return await client.post("/hotels/rooms/create", json=r_request.model_dump(mode="json"),
                             headers={"Authorization": f"Bearer {TEST_ADMIN_TOKEN}"})


async def make_update_room(client, id, prestige="test prestige", fine=11, is_allowed=True):
    r_request = RoomUpdateSchema(
        id=id,
        prestige=prestige,
        fine=fine,
        is_allowed = is_allowed
    )
    return await client.patch("/hotels/rooms/update", json=r_request.model_dump(mode="json"),
                              headers={"Authorization": f"Bearer {TEST_ADMIN_TOKEN}"})


async def make_delete_room(client, room_id):
    return await client.delete(f"/hotels/rooms/delete/{room_id}",
                               headers={"Authorization": f"Bearer {TEST_ADMIN_TOKEN}"})


async def make_delete_hotel(client, hotel_id):
    return await client.delete(f"/hotels/delete/{hotel_id}", headers={"Authorization": f"Bearer {TEST_ADMIN_TOKEN}"})


async def make_book_room(client, room_id, token : str, check_in=datetime.now() + timedelta(hours=24),
                         check_out=datetime.now() + timedelta(hours=48)):
    b_request = BookingRequestSchema(
        room_id=uuid.UUID(room_id),
        check_in=check_in,
        check_out=check_out
    )
    return await client.post("/bookings/book", json=b_request.model_dump(mode="json"), headers={"Authorization": f"Bearer {token}"})

async def make_cancel_booking_room(client, booking_id, token : str):
    return await client.delete(f"bookings/cancel/{booking_id}", headers={"Authorization": f"Bearer {token}"})

async def make_get_all_bookings(client, token : str):
    return await client.get("/bookings/get", headers={"Authorization": f"Bearer {token}"})
