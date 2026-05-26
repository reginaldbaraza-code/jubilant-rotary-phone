from pathlib import Path

from pydantic_settings import BaseSettings, SettingsConfigDict

BASE_DIR = Path(__file__).resolve().parent.parent


class Settings(BaseSettings):
    model_config = SettingsConfigDict(env_file=".env", extra="ignore")

    app_name: str = "Task Board"
    database_url: str = f"sqlite:///{BASE_DIR / 'tasks.db'}"
    debug: bool = True


settings = Settings()
