import uuid

import uvicorn
from fastapi import FastAPI, APIRouter

import service.auth.router
from service.auth.router import auth_router
from service.auth.schemas import JwtResponseSchema
from service.auth.services import create_access_token
from service.bookings.router import booking_router
from service.hotels.router import hotels_router

app = FastAPI()
app.include_router(auth_router)
app.include_router(hotels_router)
app.include_router(booking_router)

if __name__ == "__main__":
    uvicorn.run(app, host="0.0.0.0", port=8000)
    print("ADMIN TOKEN: ", create_access_token(JwtResponseSchema(sub=uuid.uuid4(), role="ROLE_ADMIN"), 9999999))
