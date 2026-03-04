from datetime import datetime
import uuid
from typing import Tuple, List

from pydantic import BaseModel, ConfigDict


class HotelCreateRequest(BaseModel):
    name: str
    description: str
    rating: int
    country: str
    city: str
    street: str
    house_number: str

class HotelUpdateRequest(BaseModel):
    id : uuid.UUID
    description : str
    rating : int

class SimpleHotelResponse(BaseModel):
    id: uuid.UUID
    name: str
    description: str
    rating: int
    country: str
    city: str
    street: str
    house_number: str

    model_config = ConfigDict(from_attributes=True)

class RoomCreateSchema(BaseModel):
    number: int
    prestige: str
    fine: float

    hotel_id: uuid.UUID

class RoomUpdateSchema(BaseModel):
    id : uuid.UUID

    prestige: str
    fine: float

    is_allowed: bool

class RoomInfo(BaseModel):
    id: uuid.UUID

    number: int
    prestige: str
    fine: float

    hotel_id: uuid.UUID

    bookings_dates: List[Tuple[datetime, datetime]] = None
    model_config = ConfigDict(from_attributes=True)


class FullHotelResponse(SimpleHotelResponse):
    rooms: List[RoomInfo]