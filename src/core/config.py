from pydantic_settings import BaseSettings
from typing import Optional

class Settings(BaseSettings):
    # Database
    database_url: str = "postgresql+asyncpg://qati_user:qati_password@localhost:5433/qati_db"
    
    # Ollama
    ollama_base_url: str = "http://127.0.0.1:11434"
    ollama_model: str = "gemma2:9b"
    embedding_model: str = "nomic-embed-text"
    
    # API
    api_host: str = "0.0.0.0"
    api_port: int = 7777  # Changed from 8001 to avoid conflict with existing Ollama API 
    
    class Config:
        env_file = ".env"
        case_sensitive = False

settings = Settings()
