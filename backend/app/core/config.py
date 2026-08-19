import os
from pathlib import Path
from pydantic_settings import BaseSettings
from typing import Optional

BASE_DIR = Path(__file__).resolve().parent.parent.parent

class Settings(BaseSettings):
    PROJECT_NAME: str = "AURA — Autonomous Personal AI OS"
    VERSION: str = "1.0.0"
    API_V1_STR: str = "/api/v1"
    
    # Auth & Security
    SECRET_KEY: str = "aura-super-secret-key-change-in-production-2026"
    ALGORITHM: str = "HS256"
    ACCESS_TOKEN_EXPIRE_MINUTES: int = 60 * 24 * 7 # 7 days
    
    # Database
    DATABASE_URL: str = "sqlite:///./aura.db"
    
    # Paths
    SANDBOX_DIR: Path = BASE_DIR / "sandbox"
    UPLOADS_DIR: Path = BASE_DIR / "uploads"
    
    # AI Config
    AI_PROVIDER: str = "fallback" # "openai", "local", "fallback"
    OPENAI_API_KEY: Optional[str] = None
    OPENAI_API_BASE: str = "https://api.openai.com/v1"
    AI_MODEL: str = "gpt-4o-mini"
    
    # Security Risk Threshold for Confirmation
    # Operations at or above this risk level require explicit approval
    CONFIRMATION_RISK_THRESHOLD: str = "HIGH" # LOW, MEDIUM, HIGH, CRITICAL

    class Config:
        env_file = ".env"
        extra = "ignore"

settings = Settings()

# Ensure sandbox and upload directories exist
os.makedirs(settings.SANDBOX_DIR, exist_ok=True)
os.makedirs(settings.UPLOADS_DIR, exist_ok=True)
