from fastapi import FastAPI
from app.core.config import settings
from app.api.endpoints import health, saves
import os

# Создаем папку для сохранений
os.makedirs(settings.JSON_STORAGE_PATH, exist_ok=True)

app = FastAPI(
    title=settings.PROJECT_NAME,
    description="API for JSON-file management",
    version=settings.VERSION
)

# Подключаем роутеры
app.include_router(health.router)
app.include_router(saves.router)