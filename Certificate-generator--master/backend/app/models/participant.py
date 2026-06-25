from pydantic import BaseModel, EmailStr, Field
from typing import Optional
from datetime import datetime
from enum import Enum

class ParticipantStatus(str, Enum):
    PENDING = "pending"
    CLAIMED = "claimed"

class ParticipantBase(BaseModel):
    email: EmailStr
    registered_name: str

class ParticipantCreate(ParticipantBase):
    event_id: str

class ParticipantBulkCreate(BaseModel):
    event_id: str
    participants: list[ParticipantBase]

class ParticipantInDB(ParticipantBase):
    id: str = Field(alias="_id")
    event_id: str
    display_name: Optional[str] = None
    status: ParticipantStatus = ParticipantStatus.PENDING
    token: Optional[str] = None
    token_expiry: Optional[datetime] = None
    claimed_at: Optional[datetime] = None
    certificate_url: Optional[str] = None
    created_at: datetime
    
    class Config:
        populate_by_name = True

class ParticipantResponse(ParticipantBase):
    id: str
    event_id: str
    display_name: Optional[str] = None
    status: ParticipantStatus
    claimed_at: Optional[datetime] = None
    created_at: datetime

class ClaimRequest(BaseModel):
    email: EmailStr
    event_id: str

class VerifyTokenRequest(BaseModel):
    token: str
    display_name: str
