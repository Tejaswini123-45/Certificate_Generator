from fastapi import APIRouter, Depends, HTTPException, status
from fastapi.responses import StreamingResponse
from motor.motor_asyncio import AsyncIOMotorDatabase
from datetime import datetime
from bson import ObjectId
import io

from app.database import get_database
from app.models.participant import ClaimRequest, VerifyTokenRequest, ParticipantStatus
from app.services.token_service import TokenService
from app.services.email_service import EmailService
from app.services.certificate_generator import CertificateGenerator
from app.models.event import CertificateConfig

router = APIRouter(prefix="/certificates", tags=["Certificates"])
email_service = EmailService()

@router.post("/claim")
async def claim_certificate(
    claim: ClaimRequest,
    db: AsyncIOMotorDatabase = Depends(get_database)
):
    """Initiate certificate claim process"""
    # Find participant
    participant = await db.participants.find_one({
        "email": claim.email,
        "event_id": claim.event_id
    })
    
    if not participant:
        raise HTTPException(
            status_code=404,
            detail="Email not found in participant list"
        )
    
    # Check if already claimed
    if participant.get("status") == ParticipantStatus.CLAIMED:
        raise HTTPException(
            status_code=400,
            detail="Certificate already claimed"
        )
    
    # Get event
    event = await db.events.find_one({"_id": ObjectId(claim.event_id)})
    if not event:
        raise HTTPException(status_code=404, detail="Event not found")
    
    # Generate token
    token_obj = await TokenService.create_token(
        db, str(participant["_id"]), claim.event_id
    )
    
    # Update participant with token
    await db.participants.update_one(
        {"_id": participant["_id"]},
        {
            "$set": {
                "token": token_obj.token,
                "token_expiry": token_obj.expires_at
            }
        }
    )
    
    # Send verification email
    success = await email_service.send_verification_email(
        claim.email,
        participant["registered_name"],
        event["name"],
        token_obj.token
    )
    
    if not success:
        raise HTTPException(status_code=500, detail="Failed to send email")
    
    return {
        "message": "Verification email sent",
        "expires_in_minutes": 15
    }

@router.post("/verify")
async def verify_and_generate(
    verify: VerifyTokenRequest,
    db: AsyncIOMotorDatabase = Depends(get_database)
):
    """Verify token and allow certificate generation"""
    # Validate token
    token_obj = await TokenService.validate_token(db, verify.token)
    
    if not token_obj:
        raise HTTPException(
            status_code=400,
            detail="Invalid or expired token"
        )
    
    # Get participant
    participant = await db.participants.find_one({
        "_id": ObjectId(token_obj.participant_id)
    })
    
    if not participant:
        raise HTTPException(status_code=404, detail="Participant not found")
    
    # Check if already claimed
    if participant.get("status") == ParticipantStatus.CLAIMED:
        raise HTTPException(
            status_code=400,
            detail="Certificate already claimed"
        )
    
    # Get event
    event = await db.events.find_one({"_id": ObjectId(token_obj.event_id)})
    if not event or not event.get("template_url"):
        raise HTTPException(status_code=404, detail="Event or template not found")
    
    # Generate certificate
    config = CertificateConfig(**event.get("certificate_config", {}))
    generator = CertificateGenerator(event["template_url"], config)
    
    cert_bytes = generator.generate(verify.display_name)
    
    # Mark token as used
    await TokenService.mark_token_used(db, verify.token)
    
    # Update participant
    await db.participants.update_one(
        {"_id": participant["_id"]},
        {
            "$set": {
                "display_name": verify.display_name,
                "status": ParticipantStatus.CLAIMED,
                "claimed_at": datetime.utcnow()
            }
        }
    )
    
    # Update event claimed count
    await db.events.update_one(
        {"_id": ObjectId(token_obj.event_id)},
        {"$inc": {"claimed_count": 1}}
    )
    
    # Return certificate as image
    return StreamingResponse(
        io.BytesIO(cert_bytes),
        media_type="image/png",
        headers={
            "Content-Disposition": f"attachment; filename=certificate_{verify.display_name.replace(' ', '_')}.png"
        }
    )

@router.get("/check-status/{email}/{event_id}")
async def check_claim_status(
    email: str,
    event_id: str,
    db: AsyncIOMotorDatabase = Depends(get_database)
):
    """Check if participant has already claimed certificate"""
    participant = await db.participants.find_one({
        "email": email,
        "event_id": event_id
    })
    
    if not participant:
        return {"found": False}
    
    return {
        "found": True,
        "status": participant.get("status"),
        "claimed_at": participant.get("claimed_at"),
        "display_name": participant.get("display_name")
    }
