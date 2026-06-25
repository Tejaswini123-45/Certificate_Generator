from pydantic_settings import BaseSettings
from functools import lru_cache
from typing import Optional

class Settings(BaseSettings):
    # MongoDB Atlas
    mongodb_url: Optional[str] = None
    database_name: str = "certflow_ai"
    
    # JWT
    secret_key: str = "dev-secret-key-change-in-production"
    algorithm: str = "HS256"
    access_token_expire_minutes: int = 30
    
    # AgentMail API
    agentmail_api_key: Optional[str] = None
    agentmail_from_email: Optional[str] = "noreply@certflow.ai"
    agentmail_from_name: str = "CertFlow AI"
    
    # Gemini LLM API
    gemini_api_key: Optional[str] = None
    gemini_model: str = "gemini-1.5-flash"
    
    # App URLs
    frontend_url: str = "http://localhost:5173"
    backend_url: str = "http://localhost:8000"
    token_expiry_minutes: int = 15
    
    # Security
    rate_limit_per_minute: int = 60
    
    class Config:
        env_file = ".env"
        case_sensitive = False

@lru_cache()
def get_settings():
    return Settings()
