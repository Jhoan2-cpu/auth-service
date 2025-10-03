"""
Database module - Ready for future database connection

This module provides mock data for development and testing.
When ready to connect to a real database:
1. Uncomment the SQLAlchemy imports
2. Configure the DATABASE_URL in .env
3. Replace mock functions with actual database queries
"""

from datetime import datetime, timedelta
from typing import Optional, Dict, List
import uuid
from passlib.context import CryptContext

# TODO: Uncomment when connecting to real database
# from sqlalchemy import create_engine
# from sqlalchemy.ext.declarative import declarative_base
# from sqlalchemy.orm import sessionmaker
# from app.config import settings

# Password hashing
pwd_context = CryptContext(schemes=["bcrypt"], deprecated="auto")


# ============= Mock Database =============
# This simulates a database with fake data

MOCK_USERS_DB: Dict[str, dict] = {
    "user-001": {
        "id": "user-001",
        "email": "student@example.com",
        "password_hash": pwd_context.hash("password123"),
        "first_name": "Ana",
        "last_name": "Torres",
        "role": "student",
        "state": "activo",
        "email_verified_at": datetime.utcnow() - timedelta(days=30),
        "last_access": datetime.utcnow() - timedelta(hours=2),
        "last_access_ip": "192.168.1.1",
        "created_at": datetime.utcnow() - timedelta(days=60),
        "updated_at": datetime.utcnow() - timedelta(hours=2),
    },
    "user-002": {
        "id": "user-002",
        "email": "instructor@example.com",
        "password_hash": pwd_context.hash("password123"),
        "first_name": "Juan",
        "last_name": "Pérez",
        "role": "instructor",
        "state": "activo",
        "email_verified_at": datetime.utcnow() - timedelta(days=90),
        "last_access": datetime.utcnow() - timedelta(hours=5),
        "last_access_ip": "192.168.1.10",
        "created_at": datetime.utcnow() - timedelta(days=120),
        "updated_at": datetime.utcnow() - timedelta(hours=5),
    },
    "user-003": {
        "id": "user-003",
        "email": "admin@example.com",
        "password_hash": pwd_context.hash("admin123"),
        "first_name": "Admin",
        "last_name": "System",
        "role": "admin",
        "state": "activo",
        "email_verified_at": datetime.utcnow() - timedelta(days=365),
        "last_access": datetime.utcnow() - timedelta(minutes=30),
        "last_access_ip": "192.168.1.100",
        "created_at": datetime.utcnow() - timedelta(days=365),
        "updated_at": datetime.utcnow() - timedelta(minutes=30),
    },
}

MOCK_SESSIONS_DB: Dict[str, dict] = {}


# ============= Password Utilities =============

def verify_password(plain_password: str, hashed_password: str) -> bool:
    """Verify a password against its hash"""
    return pwd_context.verify(plain_password, hashed_password)


def get_password_hash(password: str) -> str:
    """Hash a password"""
    return pwd_context.hash(password)


# ============= Mock Database Functions =============

def get_user_by_email(email: str) -> Optional[dict]:
    """
    Get user by email from mock database

    TODO: Replace with actual database query:
    ```
    db.query(User).filter(User.email == email).first()
    ```
    """
    for user in MOCK_USERS_DB.values():
        if user["email"] == email:
            return user
    return None


def get_user_by_id(user_id: str) -> Optional[dict]:
    """
    Get user by ID from mock database

    TODO: Replace with actual database query:
    ```
    db.query(User).filter(User.id == user_id).first()
    ```
    """
    return MOCK_USERS_DB.get(user_id)


def create_user(email: str, password: str, first_name: str, last_name: str, role: str = "student") -> dict:
    """
    Create a new user in mock database

    TODO: Replace with actual database insert:
    ```
    new_user = User(
        email=email,
        password_hash=get_password_hash(password),
        first_name=first_name,
        last_name=last_name,
        role=role
    )
    db.add(new_user)
    db.commit()
    db.refresh(new_user)
    return new_user
    ```
    """
    user_id = f"user-{str(uuid.uuid4())[:8]}"
    new_user = {
        "id": user_id,
        "email": email,
        "password_hash": get_password_hash(password),
        "first_name": first_name,
        "last_name": last_name,
        "role": role,
        "state": "activo",
        "email_verified_at": None,
        "last_access": None,
        "last_access_ip": None,
        "created_at": datetime.utcnow(),
        "updated_at": datetime.utcnow(),
    }
    MOCK_USERS_DB[user_id] = new_user
    return new_user


def update_user_last_access(user_id: str, ip_address: str) -> None:
    """
    Update user's last access timestamp and IP

    TODO: Replace with actual database update:
    ```
    db.query(User).filter(User.id == user_id).update({
        "last_access": datetime.utcnow(),
        "last_access_ip": ip_address
    })
    db.commit()
    ```
    """
    if user_id in MOCK_USERS_DB:
        MOCK_USERS_DB[user_id]["last_access"] = datetime.utcnow()
        MOCK_USERS_DB[user_id]["last_access_ip"] = ip_address
        MOCK_USERS_DB[user_id]["updated_at"] = datetime.utcnow()


def create_session(user_id: str, token: str, refresh_token: str, expires_at: datetime,
                   ip_address: str = None, user_agent: str = None) -> dict:
    """
    Create a new session in mock database

    TODO: Replace with actual database insert:
    ```
    new_session = Session(
        user_id=user_id,
        token=token,
        refresh_token=refresh_token,
        expires_at=expires_at,
        ip_address=ip_address,
        user_agent=user_agent
    )
    db.add(new_session)
    db.commit()
    db.refresh(new_session)
    return new_session
    ```
    """
    session_id = f"session-{str(uuid.uuid4())}"
    new_session = {
        "id": session_id,
        "user_id": user_id,
        "token": token,
        "refresh_token": refresh_token,
        "expires_at": expires_at,
        "created_at": datetime.utcnow(),
        "ip_address": ip_address,
        "user_agent": user_agent,
    }
    MOCK_SESSIONS_DB[session_id] = new_session
    return new_session


def get_session_by_token(token: str) -> Optional[dict]:
    """
    Get session by token from mock database

    TODO: Replace with actual database query:
    ```
    db.query(Session).filter(Session.token == token).first()
    ```
    """
    for session in MOCK_SESSIONS_DB.values():
        if session["token"] == token:
            return session
    return None


def delete_session(session_id: str) -> None:
    """
    Delete a session from mock database

    TODO: Replace with actual database delete:
    ```
    db.query(Session).filter(Session.id == session_id).delete()
    db.commit()
    ```
    """
    if session_id in MOCK_SESSIONS_DB:
        del MOCK_SESSIONS_DB[session_id]


# ============= Database Connection (for future use) =============

# TODO: Uncomment and configure when ready to connect to real database
"""
# Database engine
engine = create_engine(
    settings.DATABASE_URL,
    pool_size=settings.DATABASE_POOL_SIZE,
    max_overflow=settings.DATABASE_MAX_OVERFLOW,
)

# Session maker
SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)

# Base class for models
Base = declarative_base()


def get_db():
    '''Dependency to get database session'''
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()


def init_db():
    '''Initialize database tables'''
    Base.metadata.create_all(bind=engine)
"""
