import uuid
from typing import List

from sqlalchemy import ForeignKey
from sqlalchemy.orm import Mapped, mapped_column, relationship

from service.core.base_model import Base


class Hotel(Base):
    __tablename__ = 'hotels'
    id: Mapped[uuid.UUID] = mapped_column(primary_key=True, default=uuid.uuid4)
    name: Mapped[str] = mapped_column(unique=True, index=True)
    description: Mapped[str]
    rating: Mapped[int]
    country: Mapped[str]
    city: Mapped[str]
    street: Mapped[str]
    house_number: Mapped[str]

    rooms: Mapped[List["Room"]] = relationship(back_populates="hotel")


class Room(Base):
    __tablename__ = 'rooms'
    id: Mapped[uuid.UUID] = mapped_column(primary_key=True, default=uuid.uuid4)

    number: Mapped[int]
    prestige: Mapped[str]
    fine: Mapped[float]

    is_allowed: Mapped[bool] = mapped_column(default=True)

    hotel_id: Mapped[uuid.UUID] = mapped_column(ForeignKey("hotels.id", ondelete="CASCADE"))
    hotel: Mapped[Hotel] = relationship(back_populates="rooms")

    bookings: Mapped[List["Booking"]] = relationship(back_populates="room")