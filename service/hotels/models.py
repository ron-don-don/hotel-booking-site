import uuid
from typing import List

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

    rooms: Mapped[List["Room"]] = relationship(back_populates="hotel", cascade="all, delete-orphan")


