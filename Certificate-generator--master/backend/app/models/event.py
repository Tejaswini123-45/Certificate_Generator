from pydantic import BaseModel, Field
from typing import Optional, Dict
from datetime import datetime
from bson import ObjectId

class CertificateConfig(BaseModel):
    name_x: int = 500
    name_y: int = 400
    font_size: int = 60
    font_family: str = "Arial"
    font_weight: str = "Regular"
    is_italic: bool = False
    font_color: tuple[int, int, int] = (0, 0, 0)
    stroke_width: int = 0
    stroke_color: tuple[int, int, int] = (0, 0, 0)

class EventBase(BaseModel):
    name: str
    description: Optional[str] = None
    event_date: Optional[datetime] = None

class EventCreate(EventBase):
    pass

class EventUpdate(BaseModel):
    name: Optional[str] = None
    description: Optional[str] = None
    event_date: Optional[datetime] = None
    certificate_config: Optional[CertificateConfig] = None

class EventInDB(EventBase):
    id: str = Field(alias="_id")
    admin_id: str
    template_url: Optional[str] = None
    certificate_config: CertificateConfig = CertificateConfig()
    total_participants: int = 0
    claimed_count: int = 0
    created_at: datetime
    updated_at: datetime
    
    class Config:
        populate_by_name = True
        json_encoders = {ObjectId: str}

class EventResponse(EventBase):
    id: str
    admin_id: str
    template_url: Optional[str] = None
    certificate_config: CertificateConfig
    total_participants: int
    claimed_count: int
    created_at: datetime
    updated_at: datetime
