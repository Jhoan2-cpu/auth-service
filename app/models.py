from pydantic import BaseModel, EmailStr, Field
from typing import Optional
from datetime import datetime


# ============= Request Models =============

class LoginRequest(BaseModel):
    """Request model for user login"""
    email: EmailStr
    password: str = Field(..., min_length=8)


class RegisterRequest(BaseModel):
    """Request model for user registration"""
    email: EmailStr
    password: str = Field(..., min_length=8)
    first_name: str = Field(..., min_length=2, max_length=100)
    last_name: str = Field(..., min_length=2, max_length=100)
    role: str = Field(default="student", pattern="^(student|instructor|admin)$")


class TokenRefreshRequest(BaseModel):
    """Request model for token refresh"""
    refresh_token: str


class PasswordResetRequest(BaseModel):
    """Request model for password reset"""
    email: EmailStr


class PasswordResetConfirm(BaseModel):
    """Request model for password reset confirmation"""
    token: str
    new_password: str = Field(..., min_length=8)


# ============= Response Models =============

class UserResponse(BaseModel):
    """User data response model"""
    id: str
    email: str
    first_name: str
    last_name: str
    role: str
    state: str = "activo"
    email_verified_at: Optional[datetime] = None
    created_at: datetime
    updated_at: datetime

    class Config:
        from_attributes = True


class TokenResponse(BaseModel):
    """Token response model"""
    token: str
    refresh_token: Optional[str] = None
    expires_in: int
    token_type: str = "Bearer"


class LoginResponse(BaseModel):
    """Login response model"""
    success: bool = True
    data: dict

    class Config:
        json_schema_extra = {
            "example": {
                "success": True,
                "data": {
                    "token": "eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9...",
                    "user": {
                        "id": "user-123",
                        "email": "user@example.com",
                        "role": "student"
                    },
                    "expires_in": 3600
                }
            }
        }


class ErrorResponse(BaseModel):
    """Error response model"""
    success: bool = False
    error: dict

    class Config:
        json_schema_extra = {
            "example": {
                "success": False,
                "error": {
                    "code": "AUTHENTICATION_FAILED",
                    "message": "Credenciales inválidas"
                }
            }
        }


class SuccessResponse(BaseModel):
    """Generic success response model"""
    success: bool = True
    message: str


# ============= Database Models (for future DB connection) =============

class UserDB(BaseModel):
    """User database model - Ready for future DB integration"""
    id: str
    email: str
    password_hash: str
    first_name: str
    last_name: str
    role: str
    state: str = "activo"
    email_verified_at: Optional[datetime] = None
    last_access: Optional[datetime] = None
    last_access_ip: Optional[str] = None
    created_at: datetime
    updated_at: datetime

    class Config:
        from_attributes = True


class SessionDB(BaseModel):
    """Session database model - Ready for future DB integration"""
    id: str
    user_id: str
    token: str
    refresh_token: Optional[str] = None
    expires_at: datetime
    created_at: datetime
    ip_address: Optional[str] = None
    user_agent: Optional[str] = None

    class Config:
        from_attributes = True
