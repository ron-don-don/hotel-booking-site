import uuid
from typing import List

from sqlalchemy.orm import Mapped, mapped_column, relationship

from service.core.base_model import Base


class Account(Base):
    __tablename__ = "accounts"
    id: Mapped[uuid.UUID] = mapped_column(primary_key=True, default=uuid.uuid4)
    username: Mapped[str] = mapped_column(unique=True)
    password: Mapped[str] = mapped_column()

    bookings: Mapped[List["Booking"]] = relationship(back_populates="account", cascade="all, delete-orphan")


class AdminAccount(Base):
    __tablename__ = "admin_accounts"
    id: Mapped[uuid.UUID] = mapped_column(primary_key=True, default=uuid.uuid4)
    username: Mapped[str] = mapped_column(unique=True)
    password: Mapped[str] = mapped_column()