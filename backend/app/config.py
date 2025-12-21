from pydantic_settings import BaseSettings
import os

class Settings(BaseSettings):
    PROJECT_NAME: str = "Habit Tracker API"
    VERSION: str = "1.0.0"
    API_V1_STR: str = "/api/v1"
    
    # Database
    DATABASE_URL: str
    
    # Security
    SECRET_KEY: str
    ALGORITHM: str = "HS256"
    ACCESS_TOKEN_EXPIRE_MINUTES: int = 10080
    
    # CORS
    BACKEND_CORS_ORIGINS: list = ["*"]  # En producción, especifica los dominios permitidos
    
    class Config:
        env_file = ".env"
        case_sensitive = True

settings = Settings()

# Convertir postgres:// a postgresql:// para SQLAlchemy (Render usa postgres://)
if settings.DATABASE_URL.startswith("postgres://"):
    settings.DATABASE_URL = settings.DATABASE_URL.replace("postgres://", "postgresql://", 1)