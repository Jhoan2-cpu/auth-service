"""
Auth Service - FastAPI microservice for authentication
Main application file with all endpoints
"""

from fastapi import FastAPI, HTTPException, status, Request
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse
from datetime import datetime
import uuid

from app.config import settings
from app.models import (
    LoginRequest,
    RegisterRequest,
    LoginResponse,
    ErrorResponse,
    SuccessResponse,
    UserResponse,
)
from app.auth import (
    authenticate_user,
    create_tokens_for_user,
    get_current_user,
)
from app.database import (
    get_user_by_email,
    create_user,
)

# ============= FastAPI App =============

app = FastAPI(
    title=settings.APP_NAME,
    version=settings.APP_VERSION,
    description="Microservicio de autenticación para LMS",
    docs_url="/docs",
    redoc_url="/redoc",
)

# ============= CORS Configuration =============

origins = settings.CORS_ORIGINS.split(",") if settings.CORS_ORIGINS != "*" else ["*"]

app.add_middleware(
    CORSMiddleware,
    allow_origins=origins,
    allow_credentials=settings.CORS_CREDENTIALS,
    allow_methods=settings.CORS_METHODS.split(",") if settings.CORS_METHODS != "*" else ["*"],
    allow_headers=settings.CORS_HEADERS.split(",") if settings.CORS_HEADERS != "*" else ["*"],
)


# ============= Helper Functions =============

def get_client_ip(request: Request) -> str:
    """Extract client IP from request"""
    forwarded = request.headers.get("X-Forwarded-For")
    if forwarded:
        return forwarded.split(",")[0]
    return request.client.host if request.client else "unknown"


def get_user_agent(request: Request) -> str:
    """Extract user agent from request"""
    return request.headers.get("User-Agent", "unknown")


# ============= Health Check =============

@app.get("/", tags=["Health"])
@app.get("/health", tags=["Health"])
async def health_check():
    """Health check endpoint for Cloud Run"""
    return {
        "success": True,
        "service": settings.APP_NAME,
        "version": settings.APP_VERSION,
        "status": "healthy",
        "timestamp": datetime.utcnow().isoformat(),
    }


# ============= Authentication Endpoints =============

@app.post(
    "/auth/login",
    response_model=LoginResponse,
    status_code=status.HTTP_200_OK,
    tags=["Authentication"],
    summary="Login de usuario",
    description="Autentica un usuario y devuelve un token JWT",
)
async def login(login_data: LoginRequest, request: Request):
    """
    Authenticate user and return JWT token

    **Test Credentials:**
    - Student: `student@example.com` / `password123`
    - Instructor: `instructor@example.com` / `password123`
    - Admin: `admin@example.com` / `admin123`
    """
    # Get client info
    ip_address = get_client_ip(request)
    user_agent = get_user_agent(request)

    # Authenticate user
    user = authenticate_user(login_data.email, login_data.password, ip_address)

    if not user:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail={
                "success": False,
                "error": {
                    "code": "AUTHENTICATION_FAILED",
                    "message": "Credenciales inválidas"
                }
            }
        )

    # Check if user is active
    if user.get("state") != "activo":
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail={
                "success": False,
                "error": {
                    "code": "USER_INACTIVE",
                    "message": "Usuario inactivo"
                }
            }
        )

    # Create tokens
    tokens = create_tokens_for_user(user, ip_address, user_agent)

    # Return response
    return {
        "success": True,
        "data": {
            "token": tokens["token"],
            "user": {
                "id": user["id"],
                "email": user["email"],
                "first_name": user["first_name"],
                "last_name": user["last_name"],
                "role": user["role"],
            },
            "expires_in": tokens["expires_in"]
        }
    }


@app.post(
    "/auth/register",
    status_code=status.HTTP_201_CREATED,
    tags=["Authentication"],
    summary="Registro de usuario",
    description="Registra un nuevo usuario en el sistema",
)
async def register(register_data: RegisterRequest, request: Request):
    """
    Register a new user

    **Note:** This endpoint creates a new user with mock data.
    When connected to a real database, it will persist the data.
    """
    # Check if user already exists
    existing_user = get_user_by_email(register_data.email)
    if existing_user:
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail={
                "success": False,
                "error": {
                    "code": "USER_ALREADY_EXISTS",
                    "message": "El usuario ya existe"
                }
            }
        )

    # Create new user
    new_user = create_user(
        email=register_data.email,
        password=register_data.password,
        first_name=register_data.first_name,
        last_name=register_data.last_name,
        role=register_data.role,
    )

    # Get client info
    ip_address = get_client_ip(request)
    user_agent = get_user_agent(request)

    # Create tokens
    tokens = create_tokens_for_user(new_user, ip_address, user_agent)

    # Return response
    return {
        "success": True,
        "data": {
            "token": tokens["token"],
            "user": {
                "id": new_user["id"],
                "email": new_user["email"],
                "first_name": new_user["first_name"],
                "last_name": new_user["last_name"],
                "role": new_user["role"],
            },
            "expires_in": tokens["expires_in"]
        }
    }


@app.post(
    "/auth/logout",
    response_model=SuccessResponse,
    status_code=status.HTTP_200_OK,
    tags=["Authentication"],
    summary="Logout de usuario",
    description="Cierra la sesión del usuario actual",
)
async def logout(request: Request):
    """
    Logout current user

    **Note:** In the mock version, this just validates the token.
    When connected to a real database, it will invalidate the session.
    """
    # Validate token (this will raise exception if invalid)
    user = get_current_user(request.headers.get("Authorization"))

    # TODO: When connected to database, invalidate the session
    # delete_session_by_token(token)

    return {
        "success": True,
        "message": "Sesión cerrada exitosamente"
    }


@app.get(
    "/auth/me",
    status_code=status.HTTP_200_OK,
    tags=["Authentication"],
    summary="Obtener usuario actual",
    description="Obtiene la información del usuario autenticado",
)
async def get_me(request: Request):
    """
    Get current authenticated user

    **Requires:** Valid JWT token in Authorization header
    """
    # Get current user from token
    user = get_current_user(request.headers.get("Authorization"))

    # Return user info
    return {
        "success": True,
        "data": {
            "id": user["id"],
            "email": user["email"],
            "first_name": user["first_name"],
            "last_name": user["last_name"],
            "role": user["role"],
            "state": user["state"],
            "email_verified_at": user.get("email_verified_at"),
            "last_access": user.get("last_access"),
            "created_at": user["created_at"],
            "updated_at": user["updated_at"],
        }
    }


@app.post(
    "/auth/validate",
    status_code=status.HTTP_200_OK,
    tags=["Authentication"],
    summary="Validar token",
    description="Valida un token JWT y devuelve información del usuario",
)
async def validate_token(request: Request):
    """
    Validate JWT token and return user info

    **Requires:** Valid JWT token in Authorization header

    **Note:** This endpoint is useful for other microservices to validate tokens
    """
    # Get current user from token (this validates the token)
    user = get_current_user(request.headers.get("Authorization"))

    return {
        "success": True,
        "valid": True,
        "data": {
            "user_id": user["id"],
            "email": user["email"],
            "role": user["role"],
            "state": user["state"],
        }
    }


# ============= Error Handlers =============

@app.exception_handler(HTTPException)
async def http_exception_handler(request: Request, exc: HTTPException):
    """Handle HTTP exceptions"""
    return JSONResponse(
        status_code=exc.status_code,
        content=exc.detail if isinstance(exc.detail, dict) else {
            "success": False,
            "error": {
                "code": "HTTP_ERROR",
                "message": str(exc.detail)
            }
        }
    )


@app.exception_handler(Exception)
async def general_exception_handler(request: Request, exc: Exception):
    """Handle general exceptions"""
    return JSONResponse(
        status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
        content={
            "success": False,
            "error": {
                "code": "INTERNAL_SERVER_ERROR",
                "message": "Error interno del servidor" if not settings.DEBUG else str(exc)
            }
        }
    )


# ============= Startup/Shutdown Events =============

@app.on_event("startup")
async def startup_event():
    """Initialize application on startup"""
    print(f"🚀 {settings.APP_NAME} v{settings.APP_VERSION} iniciado")
    print(f"📝 Documentación disponible en: http://{settings.HOST}:{settings.PORT}/docs")
    print(f"🌍 Ambiente: {settings.ENVIRONMENT}")


@app.on_event("shutdown")
async def shutdown_event():
    """Cleanup on shutdown"""
    print(f"🛑 {settings.APP_NAME} detenido")


# ============= Run Application =============

if __name__ == "__main__":
    import uvicorn

    uvicorn.run(
        "app.main:app",
        host=settings.HOST,
        port=settings.PORT,
        reload=settings.DEBUG,
        log_level="info",
    )
