from pydantic_settings import BaseSettings
from typing import Optional

class Settings(BaseSettings):
    openai_api_key: Optional[str] = "sk-placeholder"
    gemini_api_key: Optional[str] = "placeholder"
    qdrant_url: str = "http://localhost:6333"
    qdrant_api_key: Optional[str] = None
    mcp_server_port: int = 8001
    api_port: int = 8000
    
    class Config:
        env_file = ".env"

settings = Settings()