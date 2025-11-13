from fastapi import FastAPI, Depends, HTTPException, Header
from sqlalchemy.ext.asyncio import AsyncSession
from app.database import async_session
from app.models import GameSave, ApiKey, Base
from sqlalchemy.future import select
import aiofiles
import os
from dotenv import load_dotenv

load_dotenv()
JSON_STORAGE_PATH = os.getenv("JSON_STORAGE_PATH", "./saves")
os.makedirs(JSON_STORAGE_PATH, exist_ok=True)

app = FastAPI(title="SaveCloud API", description="API for game saves management")

async def get_db():
    async with async_session() as session:
        yield session

async def validate_api_key(x_api_key: str = Header(None), db: AsyncSession = Depends(get_db)):
    if not x_api_key:
        raise HTTPException(status_code=403, detail="API Key required")
    result = await db.execute(select(ApiKey).where(ApiKey.api_key == x_api_key))
    api_key_obj = result.scalars().first()
    if not api_key_obj:
        raise HTTPException(status_code=403, detail="Invalid API Key")
    return api_key_obj

@app.get("/saves/{telegram_id}")
async def get_save(telegram_id: str, api_key: ApiKey = Depends(validate_api_key), db: AsyncSession = Depends(get_db)):
    result = await db.execute(select(GameSave).where(GameSave.telegram_id == telegram_id, GameSave.api_key_id == api_key.id))
    save = result.scalars().first()
    if not save:
        raise HTTPException(status_code=404, detail="Save not found")
    try:
        async with aiofiles.open(save.path, 'r') as f:
            content = await f.read()
        return {"save": content}
    except FileNotFoundError:
        raise HTTPException(status_code=404, detail="Save file not found")