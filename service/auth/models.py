import uuid

from sqlalchemy.orm import Mapped, mapped_column

from service.core.base_model import Base


class Account(Base):
    __tablename__ = "accounts"
    id: Mapped[uuid.UUID] = mapped_column(primary_key=True, default=uuid.uuid4)
    username: Mapped[str] = mapped_column(unique=True)
    password: Mapped[str] = mapped_column()
