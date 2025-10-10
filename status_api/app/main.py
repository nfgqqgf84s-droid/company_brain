from fastapi import FastAPI
from dotenv import load_dotenv
from app.routers.status import router as status_router
import os

load_dotenv()

app = FastAPI(
    title=os.getenv("APP_NAME", "company-brain-status"),
    version=os.getenv("APP_VERSION", "0.0.0"),
)

app.include_router(status_router, prefix="/v1")
