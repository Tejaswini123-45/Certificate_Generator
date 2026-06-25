from fastapi import Request, HTTPException
from fastapi.security.utils import get_authorization_scheme_param
import re
from typing import Optional

class SecurityMiddleware:
    """Security middleware for input validation and sanitization"""
    
    @staticmethod
    def validate_email(email: str) -> bool:
        """Validate email format"""
        pattern = r'^[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}$'
        return re.match(pattern, email) is not None
    
    @staticmethod
    def sanitize_string(text: str, max_length: int = 255) -> str:
        """Sanitize string input"""
        if not text:
            return ""
        
        # Remove potentially dangerous characters
        text = re.sub(r'[<>"\']', '', text)
        
        # Limit length
        return text[:max_length].strip()
    
    @staticmethod
    def validate_file_upload(filename: str, content_type: str) -> bool:
        """Validate file upload"""
        allowed_extensions = {'.xlsx', '.xls', '.csv', '.png', '.jpg', '.jpeg'}
        allowed_types = {
            'application/vnd.openxmlformats-officedocument.spreadsheetml.sheet',
            'application/vnd.ms-excel',
            'text/csv',
            'image/png',
            'image/jpeg'
        }
        
        # Check extension
        ext = '.' + filename.split('.')[-1].lower() if '.' in filename else ''
        if ext not in allowed_extensions:
            return False
        
        # Check content type
        return content_type in allowed_types
    
    @staticmethod
    def validate_token_format(token: str) -> bool:
        """Validate token format"""
        if not token or len(token) < 32:
            return False
        
        # Check for valid characters (base64url)
        pattern = r'^[A-Za-z0-9_-]+$'
        return re.match(pattern, token) is not None