from fastapi import FastAPI, Depends, HTTPException, Header, Request
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.future import select
import aiofiles
import aiofiles.os as async_os
import os
import uuid
from datetime import datetime
from dotenv import load_dotenv

from database import async_session
from models import GameSave, ApiKey
from schemas import SaveRequest

load_dotenv()
JSON_STORAGE_PATH = os.getenv("JSON_STORAGE_PATH", "./saves")
os.makedirs(JSON_STORAGE_PATH, exist_ok=True)

app = FastAPI(title="SaveCloud API", description="API for JSON saves management")

async def get_db():
    async with async_session() as session:
        try:
            yield session
        except Exception:
            await session.rollback()
            raise
        finally:
            await session.close()

async def validate_api_key(x_api_key: str = Header(None), db: AsyncSession = Depends(get_db)):
    if not x_api_key:
        raise HTTPException(status_code=403, detail="API Key required")
    result = await db.execute(select(ApiKey).where(ApiKey.api_key == x_api_key))
    api_key_obj = result.scalars().first()
    if not api_key_obj:
        raise HTTPException(status_code=403, detail="Invalid API Key")
    return api_key_obj

@app.get("/saves/{telegram_id}")
async def get_save(
        telegram_id: str,
        api_key: ApiKey = Depends(validate_api_key),
        db: AsyncSession = Depends(get_db)
):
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

@app.post("/saves/{telegram_id}")
async def update_save(
        telegram_id: str,
        request: SaveRequest,
        fastapi_request: Request,
        api_key: ApiKey = Depends(validate_api_key),
        db: AsyncSession = Depends(get_db)
):
    content_length = fastapi_request.headers.get('content-length')
    if content_length and int(content_length) > 10_485_760: # 10 MB
        raise HTTPException(status_code=413, detail="File too large")

    result = await db.execute(select(GameSave).where(GameSave.telegram_id == telegram_id, GameSave.api_key_id == api_key.id))
    save = result.scalars().first()

    # Формируем уникальный путь к файлу
    file_path = os.path.join(JSON_STORAGE_PATH, f"{telegram_id}_{uuid.uuid4().hex[:8]}.json")

    try:
        async with aiofiles.open(file_path, 'w') as f:
            await f.write(request.save)
    except (OSError, IOError) as e:
        raise HTTPException(status_code=500, detail=f"Failed to save file: {str(e)}")

    if save:
        old_path = save.path
        save.path = file_path
        save.updated_at = datetime.utcnow()
        status = "updated"
    else:
        new_save = GameSave(
            telegram_id=telegram_id,
            api_key_id=api_key.id,
            path=file_path
        )
        db.add(new_save)
        old_path = None
        status = "created"

    try:
        # Пытаемся применить изменения в БД
        await db.commit()
    except Exception as e:
        # Если коммит не удался - откатываем файловые изменения
        try:
            # Удаляем новый, неиспользуемый файл
            await async_os.remove(file_path)
        except FileNotFoundError:
            pass  # Если не успел создаться
        raise e  # Пробрасываем ошибку БД наверх

    # Если коммит удался - удаляем старый файл
    if old_path:
        try:
            await async_os.remove(old_path)
        except FileNotFoundError:
            pass

    return {"status": status, "telegram_id": telegram_id}