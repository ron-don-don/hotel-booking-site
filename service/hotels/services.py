import os
import uuid
from typing import Optional, List

import aiofiles
from fastapi import UploadFile, Depends
from sqlalchemy import delete, select
from sqlalchemy.exc import IntegrityError
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.orm import selectinload
from starlette.concurrency import run_in_threadpool
from starlette.responses import FileResponse

from service.core.config import IMAGES_PATH
from service.core.exceptions import HotelAlreadyExistsException, HotelNotFoundException
from service.core.postgresql_db import get_db
from service.core.utils import dump_model
from service.hotels.models import Hotel
from service.hotels.schemas import HotelCreateSchema, HotelUpdateSchema, HotelSimpleResponseSchema, \
    HotelFullResponseSchema
from service.rooms.schemas import RoomSimpleResponseSchema


def get_hotels_service(session: AsyncSession = Depends(get_db)):
    return HotelService(session)


class HotelService:
    def __init__(self, session: AsyncSession):
        self.session = session

    @staticmethod
    def __get_path(image_name: str) -> str:
        return os.path.join(IMAGES_PATH, image_name)

    @staticmethod
    async def delete_image(image_name: str):
        await run_in_threadpool(os.remove, HotelService.__get_path(image_name))

    @staticmethod
    async def create_or_update_image(image_name: str, file: UploadFile):
        async with aiofiles.open(HotelService.__get_path(image_name), "wb") as image_file:
            await image_file.write(await file.read())

    async def create_hotel(self, request: HotelCreateSchema):
        hotel = Hotel(**request.model_dump())
        async with self.session.begin():
            self.session.add(hotel)
            try:
                await self.session.flush()
            except IntegrityError:
                raise HotelAlreadyExistsException()

    async def update_hotel_info(self, request: HotelUpdateSchema):
        async with self.session.begin():
            hotel: Optional[Hotel] = await self.session.get(Hotel, request.id)
            if hotel is None:
                raise HotelNotFoundException()
            dump_model(request, hotel)
            try:
                await self.session.flush()
            except IntegrityError:
                raise HotelAlreadyExistsException()

    async def get_hotel_info_by_id(self, hotel_id: uuid.UUID) -> HotelFullResponseSchema:
        hotel: Hotel | None = (await self.session.execute(
            select(Hotel).where(Hotel.id == hotel_id).options(selectinload(Hotel.rooms)))).scalar_one_or_none()
        if hotel is None:
            raise HotelNotFoundException()
        rooms_response: List[RoomSimpleResponseSchema] = [RoomSimpleResponseSchema.model_validate(room) for room in
                                                          hotel.rooms]
        return HotelFullResponseSchema(
            **hotel.__dict__,
            rooms_schemas=rooms_response
        )

    async def get_hotel_image_by_id(self, id: uuid.UUID) -> FileResponse:
        if os.path.exists(self.__get_path(str(id))):
            return FileResponse(self.__get_path(str(id)), media_type="image/jpg")
        raise RuntimeError()

    async def get_all_hotels_info(self) -> List[HotelSimpleResponseSchema]:
        hotels = (await self.session.execute(select(Hotel))).scalars()
        hotels_response: List[HotelSimpleResponseSchema] = [HotelSimpleResponseSchema.model_validate(hotel) for hotel in
                                                            hotels]
        return hotels_response

    async def delete_hotel(self, hotel_id: uuid.UUID):
        try:
            await HotelService.delete_image(str(hotel_id))
        except FileNotFoundError:
            pass
        async with self.session.begin():
            await self.session.execute(delete(Hotel).where(Hotel.id == hotel_id))
