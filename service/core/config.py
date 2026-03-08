import os
from datetime import timedelta
from pathlib import Path

from dotenv import load_dotenv
from fastapi.security import OAuth2PasswordBearer
from passlib.context import CryptContext

load_dotenv(dotenv_path=Path(__file__).parent.parent.parent / ".env")

POSTGRES_URL = os.getenv("POSTGRES_URL")
REDIS_PORT = os.getenv("REDIS_PORT")
SECRET_KEY = os.getenv("SECRET_KEY")
ALGORITHM = os.getenv("ALGORITHM")
ALLOWED_DELTA_HOURS = timedelta(hours=float(os.getenv("ALLOWED_DELTA_HOURS")))
TOKEN_EXP_TIME = int(os.getenv("TOKEN_EXP_TIME"))
IMAGES_PATH = os.getenv("IMAGES_PATH")

if not os.path.exists(IMAGES_PATH):
    os.mkdir(IMAGES_PATH)

if SECRET_KEY is None:
    raise RuntimeError("Environment variables not set")

pwd_context = CryptContext(schemes=["bcrypt"], deprecated="auto")

oauth2_scheme = OAuth2PasswordBearer(tokenUrl="/auth/login")
