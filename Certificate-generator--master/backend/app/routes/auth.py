from fastapi import APIRouter, Depends, HTTPException, status, Request
from fastapi.security import OAuth2PasswordRequestForm
from datetime import datetime, timedelta
from bson import ObjectId
from slowapi import Limiter
from slowapi.util import get_remote_address

from app.database import get_database
from app.models.admin import AdminCreate, AdminLogin, AdminResponse, Token
from app.middleware.auth_middleware import (
    get_password_hash,
    verify_password,
    create_access_token,
    get_current_active_admin
)
from app.middleware.security import SecurityMiddleware
from app.config import get_settings

router = APIRouter(prefix="/auth", tags=["Authentication"])
settings = get_settings()
limiter = Limiter(key_func=get_remote_address)

@router.post("/register", response_model=AdminResponse, status_code=status.HTTP_201_CREATED)
@limiter.limit("5/minute")
async def register_admin(
    request: Request,
    admin: AdminCreate,
    db = Depends(get_database)
):
    """Register new admin with enhanced validation"""
    
    # Validate email format
    if not SecurityMiddleware.validate_email(admin.email):
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Invalid email format"
        )
    
    # Validate password strength
    if len(admin.password) < 8:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Password must be at least 8 characters long"
        )
    
    # Sanitize inputs
    admin.full_name = SecurityMiddleware.sanitize_string(admin.full_name, 100)
    admin.organization = SecurityMiddleware.sanitize_string(admin.organization or "", 100)
    
    # Check if email exists
    existing = await db.admins.find_one({"email": admin.email})
    if existing:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Email already registered"
        )
    
    # Create admin
    try:
        admin_doc = {
            "email": admin.email,
            "full_name": admin.full_name,
            "organization": admin.organization,
            "hashed_password": get_password_hash(admin.password),
            "created_at": datetime.utcnow(),
            "is_active": True
        }
        
        result = await db.admins.insert_one(admin_doc)
        admin_doc["id"] = str(result.inserted_id)
        
        # Return response with proper field mapping
        return AdminResponse(
            id=admin_doc["id"],
            email=admin_doc["email"],
            full_name=admin_doc["full_name"],
            organization=admin_doc.get("organization"),
            created_at=admin_doc["created_at"],
            is_active=admin_doc["is_active"]
        )
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Failed to create admin account: {str(e)}"
        )

@router.post("/login", response_model=Token)
@limiter.limit("10/minute")
async def login(
    request: Request,
    form_data: OAuth2PasswordRequestForm = Depends(),
    db = Depends(get_database)
):
    """Admin login with enhanced security"""
    
    # Validate email format
    if not SecurityMiddleware.validate_email(form_data.username):
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Invalid email format"
        )
    
    try:
        admin = await db.admins.find_one({"email": form_data.username})
        
        if not admin or not verify_password(form_data.password, admin["hashed_password"]):
            raise HTTPException(
                status_code=status.HTTP_401_UNAUTHORIZED,
                detail="Incorrect email or password",
                headers={"WWW-Authenticate": "Bearer"},
            )
        
        if not admin.get("is_active", True):
            raise HTTPException(
                status_code=status.HTTP_401_UNAUTHORIZED,
                detail="Account is deactivated"
            )
        
        access_token_expires = timedelta(minutes=settings.access_token_expire_minutes)
        access_token = create_access_token(
            data={"sub": admin["email"]}, expires_delta=access_token_expires
        )
        
        return {"access_token": access_token, "token_type": "bearer"}
    
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Login failed: {str(e)}"
        )

@router.get("/me", response_model=AdminResponse)
async def get_current_admin_info(
    current_admin = Depends(get_current_active_admin)
):
    """Get current admin info"""
    return current_admin
