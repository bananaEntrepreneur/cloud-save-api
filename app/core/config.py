from pydantic_settings import BaseSettings


class Settings(BaseSettings):
    PROJECT_NAME: str = "SaveCloud API"
    VERSION: str = "1.0.0"

    DATABASE_URL: str
    JSON_STORAGE_PATH: str = "./saves"

    class Config:
        env_file = ".env"


settings = Settings()