from fastapi import APIRouter, HTTPException, Request, Depends
from sqlalchemy.ext.asyncio import AsyncSession
from aiofiles import open
from app.api.dependencies import validate_api_key, get_db
from app.database.models import ApiKey
from app.schemas.saves import SaveRequest
from app.services.save_service import SaveService

router = APIRouter(prefix="/saves", tags=["saves"])


@router.get("/{telegram_id}")
async def get_save(
        telegram_id: str,
        api_key: ApiKey = Depends(validate_api_key),
        db: AsyncSession = Depends(get_db)
):
    save_service = SaveService(db)
    save = await save_service.get_save(telegram_id, api_key.id)

    if not save:
        raise HTTPException(status_code=404, detail="Save not found")

    try:
        async with open(save.path, 'r') as f:
            content = await f.read()
        return {"save": content}
    except FileNotFoundError:
        raise HTTPException(status_code=404, detail="Save file not found")


@router.post("/{telegram_id}")
async def update_save(
        telegram_id: str,
        request: SaveRequest,
        fastapi_request: Request,
        api_key: ApiKey = Depends(validate_api_key),
        db: AsyncSession = Depends(get_db)
):
    # Проверка размера
    content_length = fastapi_request.headers.get('content-length')
    if content_length and int(content_length) > 10_485_760: # 10 MB
        raise HTTPException(status_code=413, detail="File too large")

    save_service = SaveService(db)

    try:
        status = await save_service.create_or_update_save(
            telegram_id, api_key.id, request.save
        )
        return {"status": status, "telegram_id": telegram_id}
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))