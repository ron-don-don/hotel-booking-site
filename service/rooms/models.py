import uuid
from typing import List

from sqlalchemy import ForeignKey
from sqlalchemy.orm import Mapped, mapped_column, relationship

from service.core.base_model import Base
from service.hotels.models import Hotel


class Room(Base):
    __tablename__ = 'rooms'
    id: Mapped[uuid.UUID] = mapped_column(primary_key=True, default=uuid.uuid4)

    number: Mapped[int]
    prestige: Mapped[str]
    fine: Mapped[float]

    is_available: Mapped[bool] = mapped_column(default=True)

    hotel_id: Mapped[uuid.UUID] = mapped_column(ForeignKey("hotels.id", ondelete="CASCADE"))
    hotel: Mapped[Hotel] = relationship(back_populates="rooms")

    bookings: Mapped[List["Booking"]] = relationship(back_populates="room", cascade="all, delete-orphan")
