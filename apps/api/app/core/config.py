from pathlib import Path

from pydantic_settings import BaseSettings, SettingsConfigDict

BASE_DIR = Path(__file__).resolve().parents[2]


class Settings(BaseSettings):
    model_config = SettingsConfigDict(env_file=BASE_DIR / ".env", extra="ignore")

    cors_origins: list[str] = ["http://localhost:3000"]
    ollama_base_url: str = "http://localhost:11434/v1"
    groq_api_key: str = ""
    gemini_api_key: str = ""
    database_url: str = "postgresql+asyncpg://arena:arena@localhost:5432/arena"


settings = Settings()
