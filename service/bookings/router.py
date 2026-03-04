import uuid
from datetime import timedelta, datetime
from typing import List

from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy import select, delete
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.orm import selectinload, joinedload
from starlette import status

from service import bookings
from service.auth.models import Account
from service.auth.services import verify_user, get_id_from_token
from service.bookings.models import Booking
from service.bookings.schemas import BookingRequestSchema, BookingResponseSchema
from service.core.config import ALLOWED_DELTA_HOURS
from service.core.postgresql_db import get_db
from service.hotels.models import Room

booking_router = APIRouter(prefix="/bookings", tags=["bookings"])


@booking_router.post("/book")
async def book_room(booking: BookingRequestSchema, session: AsyncSession = Depends(get_db),
                    token: str = Depends(verify_user)):
    async with session.begin():
        if (booking.check_in + ALLOWED_DELTA_HOURS <= datetime.now()) and (booking.check_out - ALLOWED_DELTA_HOURS <= booking.check_in):
            raise HTTPException(status_code=status.HTTP_409_CONFLICT)
        account_id = uuid.UUID(get_id_from_token(token))
        account = await session.get(Account, account_id, options=[selectinload(Account.bookings)])

        if len(account.bookings) >= 10:
            raise HTTPException(status_code=status.HTTP_418_IM_A_TEAPOT)

        room = (await session.execute(
            select(Room).where(Room.id == booking.room_id).options(selectinload(Room.bookings)))).scalar_one_or_none()
        if room is None:
            raise HTTPException(status_code=status.HTTP_404_NOT_FOUND)
        for b in room.bookings:
            if (booking.check_in + ALLOWED_DELTA_HOURS >= b.check_in) and (booking.check_out - ALLOWED_DELTA_HOURS <= b.check_out):
                raise HTTPException(status_code=status.HTTP_409_CONFLICT)
        session.add(Booking(**booking.model_dump(), account_id=account_id))


@booking_router.delete("/cancel/{booking_id}", dependencies=[Depends(verify_user)])
async def cancel_booking_room(booking_id: uuid.UUID, session: AsyncSession = Depends(get_db)):
    async with session.begin():
        booking = await session.get(Booking, booking_id)
        if booking is None:
            raise HTTPException(status_code=status.HTTP_404_NOT_FOUND)
        if datetime.now() + ALLOWED_DELTA_HOURS * 6 <= booking.check_in:
            await session.execute(delete(Booking).where(Booking.id == booking_id))
        else:
            raise HTTPException(status_code=status.HTTP_409_CONFLICT)


@booking_router.get("/get")
async def get_bookings(session: AsyncSession = Depends(get_db), token: str = Depends(verify_user)):
    bookings = (await session.execute(select(Booking).where(Booking.account_id == uuid.UUID(get_id_from_token(token))).options(
        joinedload(Booking.room).joinedload(Room.hotel)))).scalars()

    b_response = [BookingResponseSchema(check_in=book.check_in, check_out=book.check_out, room_number=book.room.number,
                                        room_prestige=book.room.prestige, room_fine=book.room.fine,
                                        hotel_name=book.room.hotel.name, hotel_id=book.room.hotel.id, id=book.id) for
                  book in bookings]
    return b_response
