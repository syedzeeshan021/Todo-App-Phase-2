from pydantic_settings import BaseSettings
from typing import Optional
from pathlib import Path

class Settings(BaseSettings):
    DATABASE_URL: str = ""
    BETTER_AUTH_SECRET: str = ""
    BETTER_AUTH_URL: str = "http://localhost:8000"
    ACCESS_TOKEN_EXPIRE_MINUTES: int = 60 * 24 * 7  # 7 days
    GEMINI_API_KEY: Optional[str] = None
    
    class Config:
        env_file = str(Path(__file__).resolve().parent.joinpath('.env'))
        env_file_encoding = 'utf-8'
        case_sensitive = False
    
settings = Settings()