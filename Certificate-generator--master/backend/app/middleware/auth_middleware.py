from datetime import datetime, timedelta
from typing import Optional
from jose import JWTError, jwt
import hashlib
from fastapi import Depends, HTTPException, status
from fastapi.security import OAuth2PasswordBearer
from motor.motor_asyncio import AsyncIOMotorDatabase
from app.config import get_settings
from app.database import get_database
from app.models.admin import TokenData, AdminInDB

settings = get_settings()
oauth2_scheme = OAuth2PasswordBearer(tokenUrl="/api/auth/login")

def verify_password(plain_password: str, hashed_password: str) -> bool:
    """Verify password with simple hash for testing"""
    try:
        # Simple SHA256 hash for testing (not production-ready)
        test_hash = hashlib.sha256(plain_password.encode()).hexdigest()
        return test_hash == hashed_password
    except Exception:
        return False

def get_password_hash(password: str) -> str:
    """Hash password with simple hash for testing"""
    if len(password) < 8:
        raise ValueError("Password must be at least 8 characters long")
    # Simple SHA256 hash for testing (not production-ready)
    return hashlib.sha256(password.encode()).hexdigest()

def create_access_token(data: dict, expires_delta: Optional[timedelta] = None):
    """Create JWT token with enhanced security"""
    to_encode = data.copy()
    if expires_delta:
        expire = datetime.utcnow() + expires_delta
    else:
        expire = datetime.utcnow() + timedelta(minutes=settings.access_token_expire_minutes)
    
    # Add additional claims for security
    to_encode.update({
        "exp": expire,
        "iat": datetime.utcnow(),
        "type": "access_token"
    })
    
    encoded_jwt = jwt.encode(to_encode, settings.secret_key, algorithm=settings.algorithm)
    return encoded_jwt

async def get_current_admin(
    token: str = Depends(oauth2_scheme),
    db = Depends(get_database)
) -> AdminInDB:
    """Get current admin with enhanced validation"""
    credentials_exception = HTTPException(
        status_code=status.HTTP_401_UNAUTHORIZED,
        detail="Could not validate credentials",
        headers={"WWW-Authenticate": "Bearer"},
    )
    
    try:
        payload = jwt.decode(token, settings.secret_key, algorithms=[settings.algorithm])
        email: str = payload.get("sub")
        token_type: str = payload.get("type")
        
        if email is None or token_type != "access_token":
            raise credentials_exception
            
        token_data = TokenData(email=email)
    except JWTError:
        raise credentials_exception
    
    admin = await db.admins.find_one({"email": token_data.email})
    if admin is None:
        raise credentials_exception
    
    return AdminInDB(**{**admin, "_id": str(admin["_id"])})

async def get_current_active_admin(
    current_admin: AdminInDB = Depends(get_current_admin)
) -> AdminInDB:
    """Ensure admin is active"""
    if not current_admin.is_active:
        raise HTTPException(status_code=400, detail="Inactive admin account")
    return current_admin
