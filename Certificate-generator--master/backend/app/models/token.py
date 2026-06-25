from pydantic import BaseModel, Field
from datetime import datetime
from typing import Optional
from enum import Enum

class TokenStatus(str, Enum):
    ACTIVE = "active"
    USED = "used"
    EXPIRED = "expired"

class TokenInDB(BaseModel):
    id: str = Field(alias="_id")
    token: str
    participant_id: str
    event_id: str
    status: TokenStatus = TokenStatus.ACTIVE
    created_at: datetime
    expires_at: datetime
    used_at: Optional[datetime] = None
    
    class Config:
        populate_by_name = True

class TokenResponse(BaseModel):
    token: str
    expires_at: datetime
