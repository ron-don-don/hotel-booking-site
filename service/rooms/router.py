import uuid

from fastapi import APIRouter, Depends, HTTPException
from starlette import status

from service.core.exceptions import RoomAlreadyExistsException, RoomNotFoundException
from service.core.utils import verify_admin
from service.rooms.schemas import RoomCreateSchema, RoomUpdateSchema
from service.rooms.service import RoomService, get_room_service

rooms_router = APIRouter(prefix="/rooms", tags=["rooms"])


@rooms_router.post("/create", dependencies=[Depends(verify_admin)], status_code=status.HTTP_201_CREATED)
async def create_room(room_r: RoomCreateSchema, room_service: RoomService = Depends(get_room_service)):
    try:
        await room_service.create_room(room_r)
    except RoomAlreadyExistsException:
        raise HTTPException(status_code=status.HTTP_409_CONFLICT, detail="Room already exists")


@rooms_router.patch("/update", dependencies=[Depends(verify_admin)])
async def update_room(room_r: RoomUpdateSchema, room_service: RoomService = Depends(get_room_service)):
    try:
        await room_service.update_room(room_r)
    except RoomNotFoundException:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Room not found")


@rooms_router.delete("/delete/{room_id}", dependencies=[Depends(verify_admin)])
async def delete_room(room_id: uuid.UUID, room_service: RoomService = Depends(get_room_service)):
    try:
        await room_service.delete_room(room_id)
    except RoomNotFoundException:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Room not found")


@rooms_router.get("/room/{room_id}")
async def get_room(room_id: uuid.UUID, room_service: RoomService = Depends(get_room_service)):
    try:
        return await room_service.get_room_by_id(room_id)
    except RoomNotFoundException:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Room not found")