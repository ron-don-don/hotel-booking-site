from sqlalchemy.ext.asyncio import create_async_engine, async_sessionmaker

from service.core.base_model import Base
from service.core.config import POSTGRES_URL

engine = create_async_engine(POSTGRES_URL)
Session = async_sessionmaker(engine, expire_on_commit=False)

async def get_db():
    async with Session() as session:
        yield session
