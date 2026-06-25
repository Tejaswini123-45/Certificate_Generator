from fastapi import APIRouter, Depends, HTTPException, status, UploadFile, File
from motor.motor_asyncio import AsyncIOMotorDatabase
from datetime import datetime
from bson import ObjectId
from typing import List
import shutil
from pathlib import Path

from app.database import get_database
from app.models.event import EventCreate, EventUpdate, EventResponse, EventInDB
from app.models.admin import AdminInDB
from app.middleware.auth_middleware import get_current_active_admin

router = APIRouter(prefix="/events", tags=["Events"])

UPLOAD_DIR = Path("uploads/templates")
UPLOAD_DIR.mkdir(parents=True, exist_ok=True)

@router.post("/", response_model=EventResponse, status_code=status.HTTP_201_CREATED)
async def create_event(
    event: EventCreate,
    db: AsyncIOMotorDatabase = Depends(get_database),
    current_admin: AdminInDB = Depends(get_current_active_admin)
):
    """Create new event"""
    event_doc = {
        **event.dict(),
        "admin_id": current_admin.id,
        "template_url": None,
        "certificate_config": {},
        "total_participants": 0,
        "claimed_count": 0,
        "created_at": datetime.utcnow(),
        "updated_at": datetime.utcnow()
    }
    
    result = await db.events.insert_one(event_doc)
    event_doc["id"] = str(result.inserted_id)
    
    return EventResponse(
        id=event_doc["id"],
        name=event.name,
        description=event.description,
        event_date=event.event_date,
        admin_id=current_admin.id,
        template_url=None,
        certificate_config=event_doc["certificate_config"],
        total_participants=0,
        claimed_count=0,
        created_at=event_doc["created_at"],
        updated_at=event_doc["updated_at"]
    )

@router.get("/", response_model=List[EventResponse])
async def list_events(
    db: AsyncIOMotorDatabase = Depends(get_database),
    current_admin: AdminInDB = Depends(get_current_active_admin)
):
    """List all events for current admin"""
    cursor = db.events.find({"admin_id": current_admin.id})
    events = await cursor.to_list(length=100)
    
    return [EventResponse(**{**e, "id": str(e.get("_id", e.get("id")))}) for e in events]

@router.get("/{event_id}", response_model=EventResponse)
async def get_event(
    event_id: str,
    db: AsyncIOMotorDatabase = Depends(get_database),
    current_admin: AdminInDB = Depends(get_current_active_admin)
):
    """Get event by ID"""
    event = await db.events.find_one({
        "_id": ObjectId(event_id),
        "admin_id": current_admin.id
    })
    
    if not event:
        raise HTTPException(status_code=404, detail="Event not found")
    
    return EventResponse(**{**event, "id": str(event["_id"])})

@router.patch("/{event_id}", response_model=EventResponse)
async def update_event(
    event_id: str,
    event_update: EventUpdate,
    db: AsyncIOMotorDatabase = Depends(get_database),
    current_admin: AdminInDB = Depends(get_current_active_admin)
):
    """Update event"""
    update_data = {k: v for k, v in event_update.dict(exclude_unset=True).items() if v is not None}
    update_data["updated_at"] = datetime.utcnow()
    
    result = await db.events.find_one_and_update(
        {"_id": ObjectId(event_id), "admin_id": current_admin.id},
        {"$set": update_data},
        return_document=True
    )
    
    if not result:
        raise HTTPException(status_code=404, detail="Event not found")
    
    return EventResponse(**{**result, "_id": str(result["_id"])})

@router.post("/{event_id}/template")
async def upload_template(
    event_id: str,
    file: UploadFile = File(...),
    db: AsyncIOMotorDatabase = Depends(get_database),
    current_admin: AdminInDB = Depends(get_current_active_admin)
):
    """Upload certificate template"""
    # Validate file type
    if file.content_type not in ["image/png", "image/jpeg", "image/jpg"]:
        raise HTTPException(status_code=400, detail="Only PNG/JPG images allowed")
    
    # Save file
    file_path = UPLOAD_DIR / f"{event_id}_{file.filename}"
    with file_path.open("wb") as buffer:
        shutil.copyfileobj(file.file, buffer)
    
    # Update event
    await db.events.update_one(
        {"_id": ObjectId(event_id), "admin_id": current_admin.id},
        {"$set": {"template_url": str(file_path), "updated_at": datetime.utcnow()}}
    )
    
    return {"message": "Template uploaded successfully", "path": str(file_path)}

@router.delete("/{event_id}", status_code=status.HTTP_204_NO_CONTENT)
async def delete_event(
    event_id: str,
    db: AsyncIOMotorDatabase = Depends(get_database),
    current_admin: AdminInDB = Depends(get_current_active_admin)
):
    """Delete event"""
    result = await db.events.delete_one({
        "_id": ObjectId(event_id),
        "admin_id": current_admin.id
    })
    
    if result.deleted_count == 0:
        raise HTTPException(status_code=404, detail="Event not found")
