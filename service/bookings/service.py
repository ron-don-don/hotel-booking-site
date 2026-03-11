import uuid
from typing import List

from fastapi import Depends
from sqlalchemy import select, delete
from sqlalchemy.exc import IntegrityError
from sqlalchemy.ext.asyncio import AsyncSession

from service.bookings.models import Booking
from service.bookings.schemas import BookingRequestSchema, BookingResponseSchema
from service.core.config import ALLOWED_DELTA_HOURS
from service.core.exceptions import BookingIsTooShortException, BookingIsNotAvailableException, \
    BookingNotFoundException
from service.core.postgresql_db import get_db


def get_booking_service(session: AsyncSession = Depends(get_db)):
    return BookingService(session)


class BookingService:
    def __init__(self, session: AsyncSession):
        self.session = session

    async def book(self, booking_r: BookingRequestSchema, account_id: uuid.UUID):
        async with self.session.begin():
            if booking_r.check_in + ALLOWED_DELTA_HOURS * 6 >= booking_r.check_out:
                raise BookingIsTooShortException()

            bookings: List[Booking] = (await self.session.execute(select(Booking).where(Booking.room_id == booking_r.room_id).order_by(Booking.check_in))).scalars()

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
            if (await self.session.execute(delete(Booking).where(Booking.id == booking_id, Booking.account_id == account_id))).rowcount == 0:
                raise BookingNotFoundException()

    async def get_all_bookings(self, room_id: uuid.UUID) -> List[BookingResponseSchema]:
        bookings = (await self.session.execute(select(Booking).where(Booking.room_id == room_id))).scalars()

        response: List[BookingResponseSchema] = [BookingResponseSchema.model_validate(book) for book in bookings]
        return response
