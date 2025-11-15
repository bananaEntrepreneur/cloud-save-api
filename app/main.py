from fastapi import FastAPI
from contextlib import asynccontextmanager
from sqlalchemy import inspect
from sqlalchemy.ext.asyncio import create_async_engine
from app.api.endpoints import health, saves
from app.database.models import Base
from app.core.config import settings
import os

os.makedirs(settings.JSON_STORAGE_PATH, exist_ok=True)

app = FastAPI(
    title=settings.PROJECT_NAME,
    description="API for JSON-file management",
    version=settings.VERSION
)

app.include_router(health.router)
app.include_router(saves.router)