import uuid
from datetime import datetime

from sqlalchemy import ForeignKey
from sqlalchemy.orm import Mapped, mapped_column, relationship

from service.core.base_model import Base


class Booking(Base):
    __tablename__ = 'bookings'
    id: Mapped[uuid.UUID] = mapped_column(primary_key=True, default=uuid.uuid4)

    check_in: Mapped[datetime] = mapped_column()
    check_out: Mapped[datetime] = mapped_column()

    room_id: Mapped[uuid.UUID] = mapped_column(ForeignKey('rooms.id', ondelete='CASCADE'))
    account_id: Mapped[uuid.UUID] = mapped_column(ForeignKey('accounts.id', ondelete='CASCADE'))

    room: Mapped["Room"] = relationship(back_populates="bookings")
    account: Mapped["Account"] = relationship(back_populates="bookings")