import uuid

from fastapi import APIRouter, Depends, HTTPException
from starlette import status

from service.auth.services import  get_id_from_token

from service.bookings.schemas import BookingRequestSchema
from service.bookings.service import BookingService, get_booking_service
from service.core.exceptions import BookingIsNotAvailableException, BookingIsTooShortException, \
    BookingNotFoundException, BookingIsTooLongException
from service.core.utils import verify_user

booking_router = APIRouter(prefix="/bookings", tags=["bookings"])


@booking_router.post("/book", status_code=status.HTTP_201_CREATED)
async def book_room(booking: BookingRequestSchema, booking_service: BookingService = Depends(get_booking_service),
                    token: str = Depends(verify_user)):
    try:
        await booking_service.book(booking, uuid.UUID(get_id_from_token(token)))
    except BookingIsNotAvailableException:
        raise HTTPException(status_code=status.HTTP_409_CONFLICT, detail="Booking is not available")
    except BookingIsTooShortException:
        raise HTTPException(status_code=status.HTTP_409_CONFLICT, detail="Booking is too short")
    except BookingIsTooLongException:
        raise HTTPException(status_code=status.HTTP_409_CONFLICT, detail="Booking is too long")


@booking_router.delete("/cancel/{booking_id}")
async def cancel_booking_room(booking_id: uuid.UUID, token : str = Depends(verify_user), booking_service: BookingService = Depends(get_booking_service)):
    try:
        await booking_service.cancel_booking(booking_id, uuid.UUID(get_id_from_token(token)))
    except BookingNotFoundException:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Booking not found")


@booking_router.get("/all")
async def get_all_account_bookings(token: str = Depends(verify_user), booking_service: BookingService = Depends(get_booking_service)):
    return await booking_service.get_all_account_bookings(uuid.UUID(get_id_from_token(token)))