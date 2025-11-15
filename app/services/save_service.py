# save_service.py
import aiofiles
import aiofiles.os as async_os
import os
import uuid
from datetime import datetime
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.future import select
from app.database.models import GameSave
from app.core.config import settings


class SaveService:
    def __init__(self, db: AsyncSession):
        self.db = db

    async def get_save(self, telegram_id: str, api_key_id: uuid.UUID):
        result = await self.db.execute(
            select(GameSave).where(
                GameSave.telegram_id == telegram_id,
                GameSave.api_key_id == api_key_id
            )
        )
        return result.scalars().first()

    async def create_or_update_save(
            self,
            telegram_id: str,
            api_key_id: uuid.UUID,
            save_data: str
    ):
        existing_save = await self.get_save(telegram_id, api_key_id)

        # Создаем путь к файлу с проверкой директории
        filename = f"{telegram_id}_{api_key_id.hex[:8]}.json"
        file_path = os.path.join(settings.JSON_STORAGE_PATH, filename)

        # Убедимся, что директория существует
        dir_path = os.path.dirname(file_path)
        await async_os.makedirs(dir_path, exist_ok=True)

        # Записываем файл
        try:
            async with aiofiles.open(file_path, 'w', encoding='utf-8') as f:
                await f.write(save_data)
        except (OSError, IOError) as e:
            raise Exception(f"Failed to save file: {str(e)}")

        old_path = None
        if existing_save:
            old_path = existing_save.path
            existing_save.path = file_path
            existing_save.updated_at = datetime.utcnow()
            status = "updated"
        else:
            new_save = GameSave(
                telegram_id=telegram_id,
                api_key_id=api_key_id,
                path=file_path
            )
            self.db.add(new_save)
            status = "created"

        try:
            await self.db.commit()
        except Exception as e:
            # Откатываем файловые изменения при ошибке БД
            try:
                await async_os.remove(file_path)
            except FileNotFoundError:
                pass
            raise e

        # Удаляем старый файл после успешного коммита
        if old_path and old_path != file_path:
            try:
                await async_os.remove(old_path)
            except FileNotFoundError:
                pass

        return status