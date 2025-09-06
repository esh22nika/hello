
# =====================================================================================
# FILE: backend/app/config.py
# PURPOSE: Configuration settings with all required environment variables
# =====================================================================================

# from pydantic import BaseSettings
from pydantic_settings import BaseSettings

from typing import Optional

class Settings(BaseSettings):
    """Application configuration settings."""
    
    # Database Settings
    MONGODB_URL: str = "mongodb://localhost:27017/floatchat"
    REDIS_URL: str = "redis://localhost:6379"
    
    # API Keys
    MISTRAL_API_KEY: Optional[str] = None
    GROQ_API_KEY: Optional[str] = None
    HUGGINGFACE_API_TOKEN: Optional[str] = None
    
    # Embedding Settings
    EMBEDDING_MODEL: str = "all-MiniLM-L6-v2"
    EMBEDDING_DIMENSION: int = 384
    
    # Vector Database Settings
    FAISS_INDEX_PATH: str = "data/indexes/faiss_index"
    VECTOR_SEARCH_TOP_K: int = 8
    
    # Text Processing Settings
    CHUNK_SIZE: int = 400
    CHUNK_OVERLAP: int = 80
    
    # Data Ingestion Settings
    ARGO_FTP_HOST: str = "ftp.ifremer.fr"
    ARGO_FTP_PATH: str = "/ifremer/argo"
    INCOIS_BASE_URL: str = "https://incois.gov.in"
    MAX_PROFILES_INGESTION: int = 100
    MAX_PDFS_INGESTION: int = 20
    
    # Visualization Settings
    FIGURE_WIDTH_CM: float = 8.0
    FIGURE_HEIGHT_CM: float = 7.0
    CHART_DPI: int = 150
    
    # Performance Settings
    MAX_CONCURRENT_REQUESTS: int = 10
    REQUEST_TIMEOUT_SECONDS: int = 30
    CACHE_EXPIRY_HOURS: int = 24
    
    # History Management
    MAX_HISTORY_PER_USER: int = 100
    HISTORY_EXPIRY_DAYS: int = 30
    
    class Config:
        env_file = ".env"
        env_file_encoding = "utf-8"

# Global settings instance
settings = Settings()
