"""
Authentication and JWT token management
"""

from datetime import datetime, timedelta
from typing import Optional, Dict
from jose import JWTError, jwt
from fastapi import HTTPException, status, Header
from app.config import settings
from app.database import (
    get_user_by_email,
    get_user_by_id,
    verify_password,
    update_user_last_access,
    create_session,
)
import uuid


def create_access_token(data: dict, expires_delta: Optional[timedelta] = None) -> str:
    """
    Create a JWT access token

    Args:
        data: Data to encode in the token
        expires_delta: Token expiration time

    Returns:
        Encoded JWT token
    """
    to_encode = data.copy()

    if expires_delta:
        expire = datetime.utcnow() + expires_delta
    else:
        expire = datetime.utcnow() + timedelta(seconds=settings.JWT_EXPIRES_IN)

    to_encode.update({
        "exp": expire,
        "iat": datetime.utcnow(),
        "jti": str(uuid.uuid4())  # JWT ID for tracking
    })

    encoded_jwt = jwt.encode(
        to_encode,
        settings.JWT_SECRET,
        algorithm=settings.JWT_ALGORITHM
    )

    return encoded_jwt


def create_refresh_token(data: dict) -> str:
    """
    Create a JWT refresh token

    Args:
        data: Data to encode in the token

    Returns:
        Encoded JWT refresh token
    """
    to_encode = data.copy()
    expire = datetime.utcnow() + timedelta(seconds=settings.JWT_REFRESH_EXPIRES_IN)

    to_encode.update({
        "exp": expire,
        "iat": datetime.utcnow(),
        "jti": str(uuid.uuid4()),
        "type": "refresh"
    })

    encoded_jwt = jwt.encode(
        to_encode,
        settings.JWT_SECRET,
        algorithm=settings.JWT_ALGORITHM
    )

    return encoded_jwt


def decode_token(token: str) -> Dict:
    """
    Decode and validate a JWT token

    Args:
        token: JWT token to decode

    Returns:
        Decoded token payload

    Raises:
        HTTPException: If token is invalid or expired
    """
    try:
        payload = jwt.decode(
            token,
            settings.JWT_SECRET,
            algorithms=[settings.JWT_ALGORITHM]
        )
        return payload
    except JWTError as e:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail={
                "success": False,
                "error": {
                    "code": "TOKEN_INVALID",
                    "message": "Token inválido o expirado"
                }
            },
            headers={"WWW-Authenticate": "Bearer"},
        )


def authenticate_user(email: str, password: str, ip_address: str = None) -> Optional[dict]:
    """
    Authenticate a user with email and password

    Args:
        email: User email
        password: User password
        ip_address: Client IP address

    Returns:
        User dict if authentication successful, None otherwise
    """
    user = get_user_by_email(email)

    if not user:
        return None

    if not verify_password(password, user["password_hash"]):
        return None

    # Update last access
    if ip_address:
        update_user_last_access(user["id"], ip_address)

    return user


def get_current_user(authorization: Optional[str] = Header(None)) -> dict:
    """
    Get current authenticated user from JWT token

    Args:
        authorization: Authorization header with Bearer token

    Returns:
        Current user dict

    Raises:
        HTTPException: If token is missing or invalid
    """
    if not authorization:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail={
                "success": False,
                "error": {
                    "code": "TOKEN_MISSING",
                    "message": "Token de autenticación requerido"
                }
            },
            headers={"WWW-Authenticate": "Bearer"},
        )

    try:
        # Extract token from "Bearer <token>"
        scheme, token = authorization.split()
        if scheme.lower() != "bearer":
            raise HTTPException(
                status_code=status.HTTP_401_UNAUTHORIZED,
                detail={
                    "success": False,
                    "error": {
                        "code": "INVALID_AUTH_SCHEME",
                        "message": "Esquema de autenticación inválido"
                    }
                },
                headers={"WWW-Authenticate": "Bearer"},
            )
    except ValueError:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail={
                "success": False,
                "error": {
                    "code": "INVALID_TOKEN_FORMAT",
                    "message": "Formato de token inválido"
                }
            },
            headers={"WWW-Authenticate": "Bearer"},
        )

    # Decode token
    payload = decode_token(token)

    # Get user ID from token
    user_id: str = payload.get("sub")
    if user_id is None:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail={
                "success": False,
                "error": {
                    "code": "INVALID_TOKEN_PAYLOAD",
                    "message": "Token inválido"
                }
            },
            headers={"WWW-Authenticate": "Bearer"},
        )

    # Get user from database
    user = get_user_by_id(user_id)
    if user is None:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail={
                "success": False,
                "error": {
                    "code": "USER_NOT_FOUND",
                    "message": "Usuario no encontrado"
                }
            },
            headers={"WWW-Authenticate": "Bearer"},
        )

    return user


def create_tokens_for_user(user: dict, ip_address: str = None, user_agent: str = None) -> Dict[str, any]:
    """
    Create access and refresh tokens for a user

    Args:
        user: User dict
        ip_address: Client IP address
        user_agent: Client user agent

    Returns:
        Dict with tokens and expiration info
    """
    # Create access token
    access_token = create_access_token(
        data={"sub": user["id"], "email": user["email"], "role": user["role"]}
    )

    # Create refresh token
    refresh_token = create_refresh_token(
        data={"sub": user["id"]}
    )

    # Save session to database
    expires_at = datetime.utcnow() + timedelta(seconds=settings.JWT_EXPIRES_IN)
    create_session(
        user_id=user["id"],
        token=access_token,
        refresh_token=refresh_token,
        expires_at=expires_at,
        ip_address=ip_address,
        user_agent=user_agent
    )

    return {
        "token": access_token,
        "refresh_token": refresh_token,
        "expires_in": settings.JWT_EXPIRES_IN,
        "token_type": "Bearer"
    }
