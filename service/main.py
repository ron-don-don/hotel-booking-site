import uvicorn
from fastapi import FastAPI, APIRouter

import service.auth.handlers
from service.auth.handlers import auth_router

app = FastAPI()
app.include_router(auth_router)

if __name__ == "main":
    uvicorn.run(app, host="0.0.0.0", port=8000)
