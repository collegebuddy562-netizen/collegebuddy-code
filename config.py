"""
Configuration settings for College Buddy API
"""
import os
from typing import Optional

class Settings:
    # Database
    DATABASE_URL: str = "sqlite:///./collegebuddy.db"
    
    # Security
    SECRET_KEY: str = os.getenv("SECRET_KEY", "your-super-secret-key-change-this-in-production-2024")
    ALGORITHM: str = "HS256"
    ACCESS_TOKEN_EXPIRE_MINUTES: int = 480  # 8 hours
    
    # CORS
    ALLOWED_ORIGINS: list = ["*"]  # In production, specify exact origins
    
    # PromoCode settings
    DEFAULT_PROMOCODE_VALIDITY_HOURS: int = 24
    MAX_PROMOCODE_VALIDITY_HOURS: int = 168  # 1 week
    
    # Pagination
    DEFAULT_PAGE_SIZE: int = 50
    MAX_PAGE_SIZE: int = 100

# Global settings instance
settings = Settings()

# Export commonly used values for backward compatibility
SECRET_KEY = settings.SECRET_KEY
ALGORITHM = settings.ALGORITHM
