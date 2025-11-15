from pydantic_settings import BaseSettings
import os


class Settings(BaseSettings):
    PROJECT_NAME: str = "SaveCloud API"
    VERSION: str = "1.0.0"

    DATABASE_URL: str
    JSON_STORAGE_PATH: str = os.getenv("JSON_STORAGE_PATH", "./saves")

    class Config:
        env_file = ".env"


settings = Settings()