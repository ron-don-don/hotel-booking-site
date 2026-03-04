import uuid

from fastapi import APIRouter, HTTPException
from fastapi.params import Depends
from sqlalchemy import select, delete
from sqlalchemy.exc import IntegrityError
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.orm import selectinload
from starlette import status

from service.auth.services import verify_admin
from service.bookings.models import Booking
from service.core.postgresql_db import get_db
from service.hotels.models import Hotel, Room
from service.hotels.schemas import HotelCreateRequest, SimpleHotelResponse, RoomInfo, FullHotelResponse, \
    RoomCreateSchema, HotelUpdateRequest, RoomUpdateSchema

hotels_router = APIRouter(prefix="/hotels", tags=["hotels"])


@hotels_router.post("/create", dependencies=[Depends(verify_admin)])
async def create_hotel(h_request: HotelCreateRequest, session: AsyncSession = Depends(get_db)):
    hotel = Hotel(**h_request.model_dump())
    async with session.begin():
        try:
            session.add(hotel)
            await session.flush()
        except IntegrityError:
            raise HTTPException(status_code=status.HTTP_409_CONFLICT, detail="This hotel already exists")

@hotels_router.patch("/update", dependencies=[Depends(verify_admin)])
async def update_hotel(h_request: HotelUpdateRequest, session: AsyncSession = Depends(get_db)):
    async with session.begin():
        hotel = await session.get(Hotel, h_request.id)
        if hotel is None:
            raise HTTPException(status_code=status.HTTP_404_NOT_FOUND)
        hotel.description = h_request.description
        hotel.rating = h_request.rating


@hotels_router.get("/get_all")
async def get_hotels(session: AsyncSession = Depends(get_db)):
    hotels = (await session.execute(select(Hotel))).scalars()
    return [SimpleHotelResponse.model_validate(hotel) for hotel in hotels]


@hotels_router.delete("/delete/{hotel_id}", dependencies=[Depends(verify_admin)])
async def delete_hotel(hotel_id : uuid.UUID, session : AsyncSession = Depends(get_db)):
    async with session.begin():
        if (await session.execute(delete(Hotel).where(Hotel.id == hotel_id))).rowcount == 0:
            raise HTTPException(status_code=status.HTTP_404_NOT_FOUND)


@hotels_router.get("/get_concrete/{hotel_id}")
async def get_concrete_hotel(hotel_id: uuid.UUID, session: AsyncSession = Depends(get_db)):
    hotel: Hotel = (await session.execute(select(Hotel).where(Hotel.id == hotel_id).options(
        selectinload(Hotel.rooms).selectinload(Room.bookings)))).scalar_one_or_none()
    if hotel is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND)
    rooms_resp = list()
    for room in hotel.rooms:
        dates_resp = list()
        for booking in room.bookings:
            dates_resp.append((booking.check_in, booking.check_out))
        room_resp: RoomInfo = RoomInfo.model_validate(room)
        room_resp.bookings_dates = dates_resp
        rooms_resp.append(room_resp)
    hotel_resp = FullHotelResponse.model_validate(hotel)
    hotel_resp.rooms = rooms_resp
    return hotel_resp


@hotels_router.patch("/rooms/update", dependencies=[Depends(verify_admin)])
async def update_room(r_request: RoomUpdateSchema, session: AsyncSession = Depends(get_db)):
    async with session.begin():
        room = await session.get(Room, r_request.id)
        if room is None:
            raise HTTPException(status_code=status.HTTP_404_NOT_FOUND)
        room.fine = r_request.fine
        room.prestige = r_request.prestige
        room.is_allowed = r_request.is_allowed

@hotels_router.post("/rooms/create", dependencies=[Depends(verify_admin)])
async def create_room(r_request: RoomCreateSchema, session: AsyncSession = Depends(get_db)):
    async with session.begin():
        hotel: Hotel = (await session.execute(select(Hotel).where(Hotel.id == r_request.hotel_id).options(
            selectinload(Hotel.rooms)))).scalar_one_or_none()
        if hotel is None:
            raise HTTPException(status_code=status.HTTP_404_NOT_FOUND)
        room = next((r for r in hotel.rooms if r.number == r_request.number), None)
        if room is None:
            hotel.rooms.append(Room(**r_request.model_dump()))
        else:
            raise HTTPException(status_code=status.HTTP_409_CONFLICT)


@hotels_router.delete("/rooms/delete/{room_id}", dependencies=[Depends(verify_admin)])
async def delete_room(room_id: uuid.UUID, session: AsyncSession = Depends(get_db)):
    async with session.begin():
        if (await session.execute(delete(Room).where(Room.id == room_id))).rowcount == 0:
            raise HTTPException(status_code=status.HTTP_404_NOT_FOUND)