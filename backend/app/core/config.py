"""
Configuration Management
"""

from pydantic_settings import BaseSettings
from typing import List


class Settings(BaseSettings):
    """Application settings."""
    
    # App settings
    APP_NAME: str = "AI Study Assistant"
    VERSION: str = "2.0.0"
    ENVIRONMENT: str = "development"
    
    # API settings
    API_PREFIX: str = "/api"
    
    # CORS
    CORS_ORIGINS: List[str] = [
        "http://localhost:3000",
        "http://localhost:5173",
        "http://127.0.0.1:3000",
        "http://127.0.0.1:5173"
    ]
    
    # Ollama settings
    OLLAMA_BASE_URL: str = "http://localhost:11434"
    MODEL_NAME: str = "qwen2.5:7b"
    MODEL_TEMPERATURE: float = 0.1  # Low for factual answers, higher (0.7) for creative
    
    # File upload
    MAX_UPLOAD_SIZE: int = 50 * 1024 * 1024  # 50MB
    ALLOWED_EXTENSIONS: List[str] = [
        ".pdf", ".txt", ".docx", ".md", 
        ".html", ".htm", ".pptx", ".ppt"
    ]
    
    # RAG settings
    CHUNK_SIZE: int = 800  # Smaller chunks for more precise retrieval
    CHUNK_OVERLAP: int = 150  # Balanced overlap to maintain context
    RETRIEVAL_K: int = 5  # Optimal for MMR diversity and quality
    
    # Paths
    WORKSPACE_ROOT: str = "workspaces"
    UPLOAD_DIR: str = "uploads"
    
    class Config:
        env_file = ".env"
        case_sensitive = True


settings = Settings()
