import uuid

from fastapi import APIRouter, Depends, HTTPException, UploadFile, File
from starlette import status
from starlette.responses import FileResponse

from service.core.exceptions import HotelAlreadyExistsException, HotelNotFoundException
from service.core.utils import verify_admin
from service.hotels.schemas import HotelCreateSchema, HotelUpdateSchema
from service.hotels.services import get_hotels_service, HotelService

hotels_router = APIRouter(prefix="/hotels", tags=["hotels"])


@hotels_router.get("/view")
async def get_all_hotels_info(hotels_service: HotelService = Depends(get_hotels_service)):
    return await hotels_service.get_all_hotels_info()


@hotels_router.post("/create", status_code=status.HTTP_201_CREATED, dependencies=[Depends(verify_admin)])
async def create_hotel(hotel_r: HotelCreateSchema, hotel_service: HotelService = Depends(get_hotels_service)):
    try:
        await hotel_service.create_hotel(hotel_r)
    except HotelAlreadyExistsException:
        raise HTTPException(status_code=status.HTTP_409_CONFLICT, detail="Hotel already exists")


@hotels_router.patch("/update", dependencies=[Depends(verify_admin)])
async def update_hotel(hotel_r: HotelUpdateSchema, hotel_service: HotelService = Depends(get_hotels_service)):
    try:
        await hotel_service.update_hotel_info(hotel_r)
    except HotelNotFoundException:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Hotel not found")


@hotels_router.post("/image/{hotel_id}", dependencies=[Depends(verify_admin)], status_code=status.HTTP_201_CREATED)
async def create_or_update_image(hotel_id: uuid.UUID, image: UploadFile = File(...)):
    await HotelService.create_or_update_image(str(hotel_id), image)


@hotels_router.delete("/image/{hotel_id}", dependencies=[Depends(verify_admin)])
async def delete_image(hotel_id: uuid.UUID):
    try:
        await HotelService.delete_image(str(hotel_id))
    except RuntimeError:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Image not found")


@hotels_router.get("/image/{hotel_id}", response_class=FileResponse)
async def get_hotel_image(hotel_id: uuid.UUID, hotel_service: HotelService = Depends(get_hotels_service)):
    try:
        return await hotel_service.get_hotel_image_by_id(hotel_id)
    except RuntimeError:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Image not found")


@hotels_router.get("/view/{hotel_id}")
async def get_hotel_info(hotel_id: uuid.UUID, hotel_service: HotelService = Depends(get_hotels_service)):
    try:
        return await hotel_service.get_hotel_info_by_id(hotel_id)
    except HotelNotFoundException:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Hotel not found")


@hotels_router.delete("/delete/{hotel_id}")
async def delete_hotel(hotel_id: uuid.UUID, hotel_service: HotelService = Depends(get_hotels_service)):
    try:
        await hotel_service.delete_hotel(hotel_id)
    except HotelNotFoundException:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Hotel not found")
