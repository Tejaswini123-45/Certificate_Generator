from fastapi import APIRouter, Depends, HTTPException, status, UploadFile, File
from motor.motor_asyncio import AsyncIOMotorDatabase
from datetime import datetime
from bson import ObjectId
from typing import List
import pandas as pd
import io

from app.database import get_database
from app.models.participant import (
    ParticipantCreate, ParticipantBulkCreate, ParticipantResponse,
    ClaimRequest, VerifyTokenRequest, ParticipantStatus
)
from app.models.admin import AdminInDB
from app.middleware.auth_middleware import get_current_active_admin
from app.services.token_service import TokenService
# Temporarily disabled AI processor due to dependency conflicts
# from app.agents.participant_processor import AIParticipantProcessor

from app.services.email_service import EmailService
# Temporarily disabled AI processor due to dependency conflicts
# from app.agents.participant_processor import AIParticipantProcessor

router = APIRouter(prefix="/participants", tags=["Participants"])
email_service = EmailService()
# ai_processor = AIParticipantProcessor()

@router.post("/", response_model=ParticipantResponse, status_code=status.HTTP_201_CREATED)
async def add_participant(
    participant: ParticipantCreate,
    db: AsyncIOMotorDatabase = Depends(get_database),
    current_admin: AdminInDB = Depends(get_current_active_admin)
):
    """Add single participant"""
    # Verify event belongs to admin
    event = await db.events.find_one({
        "_id": ObjectId(participant.event_id),
        "admin_id": current_admin.id
    })
    if not event:
        raise HTTPException(status_code=404, detail="Event not found")
    
    # Check duplicate
    existing = await db.participants.find_one({
        "email": participant.email,
        "event_id": participant.event_id
    })
    if existing:
        raise HTTPException(status_code=400, detail="Participant already exists")
    
    # Create participant
    participant_doc = {
        **participant.dict(),
        "status": ParticipantStatus.PENDING,
        "created_at": datetime.utcnow()
    }
    
    result = await db.participants.insert_one(participant_doc)
    participant_doc["id"] = str(result.inserted_id)
    
    # Update event count
    await db.events.update_one(
        {"_id": ObjectId(participant.event_id)},
        {"$inc": {"total_participants": 1}}
    )
    
    return ParticipantResponse(**participant_doc)

@router.post("/bulk", status_code=status.HTTP_201_CREATED)
async def add_participants_bulk(
    bulk_data: ParticipantBulkCreate,
    db: AsyncIOMotorDatabase = Depends(get_database),
    current_admin: AdminInDB = Depends(get_current_active_admin)
):
    """Add multiple participants"""
    # Verify event
    event = await db.events.find_one({
        "_id": ObjectId(bulk_data.event_id),
        "admin_id": current_admin.id
    })
    if not event:
        raise HTTPException(status_code=404, detail="Event not found")
    
    # Prepare documents
    participants_docs = []
    for p in bulk_data.participants:
        # Check duplicate
        existing = await db.participants.find_one({
            "email": p.email,
            "event_id": bulk_data.event_id
        })
        if not existing:
            participants_docs.append({
                "email": p.email,
                "registered_name": p.registered_name,
                "event_id": bulk_data.event_id,
                "status": ParticipantStatus.PENDING,
                "created_at": datetime.utcnow()
            })
    
    if participants_docs:
        await db.participants.insert_many(participants_docs)
        
        # Update event count
        await db.events.update_one(
            {"_id": ObjectId(bulk_data.event_id)},
            {"$inc": {"total_participants": len(participants_docs)}}
        )
    
    return {
        "message": f"Added {len(participants_docs)} participants",
        "total": len(participants_docs)
    }

@router.post("/upload-excel")
async def upload_excel(
    event_id: str,
    file: UploadFile = File(...),
    db: AsyncIOMotorDatabase = Depends(get_database),
    current_admin: AdminInDB = Depends(get_current_active_admin)
):
    """Upload participants via Excel with AI processing"""
    # Verify event
    event = await db.events.find_one({
        "_id": ObjectId(event_id),
        "admin_id": current_admin.id
    })
    if not event:
        raise HTTPException(status_code=404, detail="Event not found")
    
    # Save uploaded file temporarily
    import tempfile
    with tempfile.NamedTemporaryFile(delete=False, suffix='.xlsx') as tmp_file:
        contents = await file.read()
        tmp_file.write(contents)
        tmp_file_path = tmp_file.name
    
    try:
        # Temporarily disabled AI processing - using basic Excel processing
        # result = await ai_processor.process(
        #     file_path=tmp_file_path,
        #     event_id=event_id,
        #     db=db,
        #     email_service=email_service,
        #     event_name=event["name"]
        # )
        
        # Basic Excel processing fallback
        df = pd.read_excel(tmp_file_path)
        
        # Validate columns
        if 'email' not in df.columns or 'name' not in df.columns:
            raise HTTPException(
                status_code=400,
                detail="Excel must have 'email' and 'name' columns"
            )
        
        # Process rows
        participants_docs = []
        for _, row in df.iterrows():
            email = str(row['email']).strip()
            name = str(row['name']).strip()
            
            # Check duplicate
            existing = await db.participants.find_one({
                "email": email,
                "event_id": event_id
            })
            if not existing:
                participants_docs.append({
                    "email": email,
                    "registered_name": name,
                    "event_id": event_id,
                    "status": ParticipantStatus.PENDING,
                    "created_at": datetime.utcnow()
                })
        
        if participants_docs:
            await db.participants.insert_many(participants_docs)
            
            # Update event count
            await db.events.update_one(
                {"_id": ObjectId(event_id)},
                {"$inc": {"total_participants": len(participants_docs)}}
            )
        
        return {
            "message": f"Basic Processing Complete: {len(participants_docs)} participants added",
            "total_processed": len(df),
            "valid_count": len(participants_docs),
            "duplicate_count": len(df) - len(participants_docs),
            "errors": [],
            "processing_summary": "Basic Excel processing completed successfully"
        }
    
    except Exception as e:
        raise HTTPException(status_code=400, detail=f"Excel Processing error: {str(e)}")
    
    finally:
        # Clean up temporary file
        import os
        try:
            os.unlink(tmp_file_path)
        except:
            pass

@router.post("/upload-excel-basic")
async def upload_excel_basic(
    event_id: str,
    file: UploadFile = File(...),
    db: AsyncIOMotorDatabase = Depends(get_database),
    current_admin: AdminInDB = Depends(get_current_active_admin)
):
    """Upload participants via Excel (basic processing without AI)"""
    # Verify event
    event = await db.events.find_one({
        "_id": ObjectId(event_id),
        "admin_id": current_admin.id
    })
    if not event:
        raise HTTPException(status_code=404, detail="Event not found")
    
    # Read Excel
    try:
        contents = await file.read()
        df = pd.read_excel(io.BytesIO(contents))
        
        # Validate columns
        if 'email' not in df.columns or 'name' not in df.columns:
            raise HTTPException(
                status_code=400,
                detail="Excel must have 'email' and 'name' columns"
            )
        
        # Process rows
        participants_docs = []
        for _, row in df.iterrows():
            email = str(row['email']).strip()
            name = str(row['name']).strip()
            
            # Check duplicate
            existing = await db.participants.find_one({
                "email": email,
                "event_id": event_id
            })
            if not existing:
                participants_docs.append({
                    "email": email,
                    "registered_name": name,
                    "event_id": event_id,
                    "status": ParticipantStatus.PENDING,
                    "created_at": datetime.utcnow()
                })
        
        if participants_docs:
            await db.participants.insert_many(participants_docs)
            
            # Update event count
            await db.events.update_one(
                {"_id": ObjectId(event_id)},
                {"$inc": {"total_participants": len(participants_docs)}}
            )
        
        return {
            "message": f"Uploaded {len(participants_docs)} participants",
            "total": len(participants_docs)
        }
    
    except Exception as e:
        raise HTTPException(status_code=400, detail=f"Error processing Excel: {str(e)}")

@router.get("/event/{event_id}", response_model=List[ParticipantResponse])
async def list_participants(
    event_id: str,
    db: AsyncIOMotorDatabase = Depends(get_database),
    current_admin: AdminInDB = Depends(get_current_active_admin)
):
    """List participants for an event"""
    # Verify event
    event = await db.events.find_one({
        "_id": ObjectId(event_id),
        "admin_id": current_admin.id
    })
    if not event:
        raise HTTPException(status_code=404, detail="Event not found")
    
    cursor = db.participants.find({"event_id": event_id})
    participants = await cursor.to_list(length=1000)
    
    return [ParticipantResponse(**{**p, "id": str(p["_id"])}) for p in participants]

@router.post("/resend-email/{participant_id}")
async def resend_verification(
    participant_id: str,
    db: AsyncIOMotorDatabase = Depends(get_database),
    current_admin: AdminInDB = Depends(get_current_active_admin)
):
    """Resend verification email"""
    participant = await db.participants.find_one({"_id": ObjectId(participant_id)})
    if not participant:
        raise HTTPException(status_code=404, detail="Participant not found")
    
    # Verify event belongs to admin
    event = await db.events.find_one({
        "_id": ObjectId(participant["event_id"]),
        "admin_id": current_admin.id
    })
    if not event:
        raise HTTPException(status_code=404, detail="Event not found")
    
    # Generate new token
    token_obj = await TokenService.create_token(
        db, str(participant["_id"]), participant["event_id"]
    )
    
    # Send email
    success = await email_service.send_verification_email(
        participant["email"],
        participant["registered_name"],
        event["name"],
        token_obj.token
    )
    
    if not success:
        raise HTTPException(status_code=500, detail="Failed to send email")
    
    return {"message": "Verification email sent"}
