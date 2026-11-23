from pydantic_settings import BaseSettings
from typing import Optional

class Settings(BaseSettings):
    DATABASE_URL: Optional[str] = "mongodb://localhost:27017/planner"
    APP_TITLE: str = "Планировщик Кумушбаевой"
    APP_DESCRIPTION: str = "API для планирования событий с БД MongoDB"
    APP_VERSION: str = "1.0.0"

    class Config:
        env_file = ".env"

settings = Settings()