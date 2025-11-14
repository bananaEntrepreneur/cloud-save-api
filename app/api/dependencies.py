from fastapi import HTTPException, Header, Depends
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.future import select
from app.database.connection import async_session
from app.database.models import ApiKey


async def get_db():
    async with async_session() as session:
        try:
            yield session
        except Exception:
            await session.rollback()
            raise
        finally:
            await session.close()


async def validate_api_key(
        x_api_key: str = Header(None),
        db: AsyncSession = Depends(get_db)
):
    if not x_api_key:
        raise HTTPException(status_code=403, detail="API Key required")

    result = await db.execute(select(ApiKey).where(ApiKey.api_key == x_api_key))
    api_key_obj = result.scalars().first()

    if not api_key_obj:
        raise HTTPException(status_code=403, detail="Invalid API Key")
    return api_key_obj