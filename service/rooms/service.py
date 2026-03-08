import uuid

from fastapi import Depends
from sqlalchemy import select, delete
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.orm import selectinload

from service.core.exceptions import RoomNotFoundException, RoomAlreadyExistsException
from service.core.postgresql_db import get_db
from service.core.utils import dump_model
from service.rooms.models import Room
from service.rooms.schemas import RoomCreateSchema, RoomUpdateSchema, RoomFullResponseSchema


def get_room_service(session: AsyncSession = Depends(get_db)):
    return RoomService(session)

class RoomService:
    def __init__(self, session : AsyncSession):
        self.session = session

    async def create_room(self, room_r: RoomCreateSchema):
        async with self.session.begin():
            room = (await self.session.execute(select(Room).where(Room.number == room_r.number))).scalar_one_or_none()
            if room is not None:
                raise RoomAlreadyExistsException()
            self.session.add(Room(**room_r.model_dump()))


    async def update_room(self, room_r: RoomUpdateSchema):
        async with self.session.begin():
            room = await self.session.get(Room, room_r.id)
            if room is None:
                raise RoomNotFoundException()
            dump_model(room_r, room)


    async def delete_room(self, room_id: uuid.UUID):
        async with self.session.begin():
            if (await self.session.execute(delete(Room).where(Room.id == room_id))).rowcount == 0:
                raise RoomNotFoundException()

    async def get_room_by_id(self, room_id: uuid.UUID) -> RoomFullResponseSchema:
        room: Room | None = (await self.session.execute(select(Room).where(Room.id == room_id).options(selectinload(Room.bookings)))).scalar_one_or_none()
        if room is None:
            raise RoomNotFoundException()
        booking_dates = [(booking.check_in, booking.checkout) for booking in room.bookings]
        response: RoomFullResponseSchema = RoomFullResponseSchema.model_validate(room)
        response.booking_dates = booking_dates
        return response