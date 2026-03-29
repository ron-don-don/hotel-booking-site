import uuid
from datetime import datetime, timedelta
from typing import List

from fastapi import Depends
from sqlalchemy import select, delete
from sqlalchemy.exc import IntegrityError
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.orm import selectinload

from service.bookings.models import Booking
from service.bookings.schemas import BookingRequestSchema, BookingResponseSchema
from service.core.config import ALLOWED_DELTA_HOURS
from service.core.exceptions import BookingIsTooShortException, BookingIsNotAvailableException, \
    BookingNotFoundException, BookingIsTooLongException
from service.core.postgresql_db import get_db
from service.rooms.models import Room


def get_booking_service(session: AsyncSession = Depends(get_db)):
    return BookingService(session)


class BookingService:
    def __init__(self, session: AsyncSession):
        self.session = session

    async def book(self, booking_r: BookingRequestSchema, account_id: uuid.UUID):
        async with self.session.begin():
            if booking_r.check_in < datetime.now() + ALLOWED_DELTA_HOURS*12 or booking_r.check_in > datetime.now() + timedelta(days=90):
                raise BookingIsNotAvailableException()
            if booking_r.check_in + ALLOWED_DELTA_HOURS * 6 >= booking_r.check_out:
                raise BookingIsTooShortException()
            if (booking_r.check_out - booking_r.check_in) > timedelta(days=30):
                raise BookingIsTooLongException()

            bookings: List[Booking] = (await self.session.execute(
                select(Booking).where(Booking.room_id == booking_r.room_id).order_by(Booking.check_in))).scalars()

            for booking in bookings:
                if booking_r.check_in <= booking.check_out + ALLOWED_DELTA_HOURS and booking_r.check_out + ALLOWED_DELTA_HOURS >= booking.check_in:
                    raise BookingIsNotAvailableException()

            self.session.add(Booking(**booking_r.model_dump(), account_id=account_id))
            try:
                await self.session.flush()
            except IntegrityError:
                raise BookingIsNotAvailableException()

    async def cancel_booking(self, booking_id: uuid.UUID, account_id: uuid.UUID):
        async with self.session.begin():
            if (await self.session.execute(
                    delete(Booking).where(Booking.id == booking_id, Booking.account_id == account_id))).rowcount == 0:
                raise BookingNotFoundException()

    async def get_all_account_bookings(self, account_id: uuid.UUID) -> List[BookingResponseSchema]:
        bookings: List[Booking] = (await self.session.execute(
            select(Booking).where(Booking.account_id == account_id).options(
                selectinload(Booking.room).selectinload(Room.hotel)))).scalars()

        response: List[BookingResponseSchema] = [
            BookingResponseSchema(**book.__dict__, room_number=book.room.number, room_prestige=book.room.prestige,
                                  room_fine=book.room.fine, hotel_id=book.room.hotel_id,
                                  hotel_name=book.room.hotel.name) for book in bookings]
        return response
