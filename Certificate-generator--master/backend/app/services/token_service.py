import secrets
from datetime import datetime, timedelta
from typing import Optional
from motor.motor_asyncio import AsyncIOMotorDatabase
from app.models.token import TokenInDB, TokenStatus
from app.config import get_settings

settings = get_settings()

class TokenService:
    """Handle token generation and validation"""
    
    @staticmethod
    def generate_token() -> str:
        """Generate secure random token"""
        return secrets.token_urlsafe(32)
    
    @staticmethod
    async def create_token(
        db: AsyncIOMotorDatabase,
        participant_id: str,
        event_id: str
    ) -> TokenInDB:
        """Create and store a new token"""
        token = TokenService.generate_token()
        now = datetime.utcnow()
        expires_at = now + timedelta(minutes=settings.token_expiry_minutes)
        
        token_doc = {
            "token": token,
            "participant_id": participant_id,
            "event_id": event_id,
            "status": TokenStatus.ACTIVE,
            "created_at": now,
            "expires_at": expires_at,
            "used_at": None
        }
        
        result = await db.tokens.insert_one(token_doc)
        token_doc["_id"] = str(result.inserted_id)
        
        return TokenInDB(**token_doc)
    
    @staticmethod
    async def validate_token(
        db: AsyncIOMotorDatabase,
        token: str
    ) -> Optional[TokenInDB]:
        """Validate token and return if valid"""
        token_doc = await db.tokens.find_one({"token": token})
        
        if not token_doc:
            return None
        
        token_obj = TokenInDB(**{**token_doc, "_id": str(token_doc["_id"])})
        
        # Check if already used
        if token_obj.status == TokenStatus.USED:
            return None
        
        # Check if expired
        if datetime.utcnow() > token_obj.expires_at:
            await db.tokens.update_one(
                {"_id": token_doc["_id"]},
                {"$set": {"status": TokenStatus.EXPIRED}}
            )
            return None
        
        return token_obj
    
    @staticmethod
    async def mark_token_used(
        db: AsyncIOMotorDatabase,
        token: str
    ):
        """Mark token as used"""
        await db.tokens.update_one(
            {"token": token},
            {
                "$set": {
                    "status": TokenStatus.USED,
                    "used_at": datetime.utcnow()
                }
            }
        )
