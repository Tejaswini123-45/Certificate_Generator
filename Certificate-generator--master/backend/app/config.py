from pydantic_settings import BaseSettings
from functools import lru_cache

class Settings(BaseSettings):
    # MongoDB Atlas
    mongodb_url: str
    database_name: str = "certflow_ai"
    
    # JWT
    secret_key: str
    algorithm: str = "HS256"
    access_token_expire_minutes: int = 30
    
    # AgentMail API
    agentmail_api_key: str
    agentmail_from_email: str
    agentmail_from_name: str = "CertFlow AI"
    
    # Groq LLM API
    groq_api_key: str
    groq_model: str = "llama-3.1-70b-versatile"
    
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
