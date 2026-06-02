"""
Authentication Routes — User Registration and Login (Bonus Feature)

These endpoints handle:
    POST /api/auth/register  → Create a new user account
    POST /api/auth/login     → Login and receive a JWT token
    GET  /api/auth/me        → Get the current user's profile

=== How JWT Authentication Works ===

1. User registers: POST /api/auth/register
   → Password is hashed with bcrypt and stored in DB

2. User logs in: POST /api/auth/login
   → Credentials are verified
   → A signed JWT token is returned
   
3. User makes authenticated requests:
   → Sends the JWT in the Authorization header
   → Server verifies the token and identifies the user

Header format: Authorization: Bearer <your_jwt_token>
"""

from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session

from app.database.connection import get_db
from app.database import crud
from app.schemas.schemas import (
    UserCreate, UserLogin, UserResponse, TokenResponse, MessageResponse
)
from app.services.auth_service import (
    hash_password, verify_password, create_access_token,
    get_required_user,
)
from app.models.database_models import User
from app.utils.logger import get_logger

logger = get_logger(__name__)

# Create a router with a prefix and tag for API docs grouping
router = APIRouter(
    prefix="/api/auth",
    tags=["Authentication"],
    responses={401: {"description": "Unauthorized"}},
)


@router.post(
    "/register",
    response_model=MessageResponse,
    status_code=status.HTTP_201_CREATED,
    summary="Register a new user",
    description="Create a new user account with username, email, and password.",
)
async def register_user(
    user_data: UserCreate,
    db: Session = Depends(get_db),
):
    """
    Register a new user account.

    - Validates that username and email are unique
    - Hashes the password with bcrypt
    - Creates the user in the database
    """
    # Check if username already exists
    existing_user = crud.get_user_by_username(db, user_data.username)
    if existing_user:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=f"Username '{user_data.username}' is already taken.",
        )

    # Check if email already exists
    existing_email = crud.get_user_by_email(db, user_data.email)
    if existing_email:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=f"Email '{user_data.email}' is already registered.",
        )

    # Hash the password and create the user
    hashed_pw = hash_password(user_data.password)
    user = crud.create_user(
        db=db,
        username=user_data.username,
        email=user_data.email,
        hashed_password=hashed_pw,
    )

    logger.info(f"New user registered: {user.username}")
    return MessageResponse(
        message=f"User '{user.username}' registered successfully! You can now log in.",
        success=True,
    )


from fastapi import Request, Form
from typing import Optional

async def get_login_credentials(
    request: Request,
    username: Optional[str] = Form(None),
    password: Optional[str] = Form(None),
) -> UserLogin:
    # 1. Check if form parameters are provided (e.g. from Swagger UI Authorize button)
    if username is not None and password is not None:
        return UserLogin(username=username, password=password)
    
    # 2. Otherwise, fallback to parsing JSON body (from React frontend)
    try:
        body = await request.json()
        u = body.get("username")
        p = body.get("password")
        if not u or not p:
            raise ValueError("Missing username or password in JSON body")
        return UserLogin(username=u, password=p)
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_422_UNPROCESSABLE_ENTITY,
            detail=f"Credentials must be provided either as Form parameters or JSON body: {str(e)}"
        )


@router.post(
    "/login",
    response_model=TokenResponse,
    summary="Login and get JWT token",
    description="Authenticate with username and password to receive a JWT access token. Accepts JSON or Form-encoded data.",
)
async def login_user(
    credentials: UserLogin = Depends(get_login_credentials),
    db: Session = Depends(get_db),
):
    """
    Authenticate a user and return a JWT token.

    The token should be included in the Authorization header
    of subsequent requests: `Authorization: Bearer <token>`
    """
    # Find the user
    user = crud.get_user_by_username(db, credentials.username)
    if not user:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid username or password.",
            headers={"WWW-Authenticate": "Bearer"},
        )

    # Verify the password
    if not verify_password(credentials.password, user.hashed_password):
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid username or password.",
            headers={"WWW-Authenticate": "Bearer"},
        )

    # Create JWT token
    access_token = create_access_token(data={"sub": user.username})

    logger.info(f"User logged in: {user.username}")
    return TokenResponse(
        access_token=access_token,
        token_type="bearer",
        user=UserResponse(
            id=user.id,
            username=user.username,
            email=user.email,
            study_streak=user.study_streak,
            longest_streak=user.longest_streak,
            last_study_date=str(
                user.last_study_date) if user.last_study_date else None,
            created_at=user.created_at,
        ),
    )


@router.get(
    "/me",
    response_model=UserResponse,
    summary="Get current user profile",
    description="Returns the profile of the currently authenticated user.",
)
async def get_profile(
    user: User = Depends(get_required_user),
):
    """
    Get the authenticated user's profile.

    Requires a valid JWT token in the Authorization header.
    """
    return UserResponse(
        id=user.id,
        username=user.username,
        email=user.email,
        study_streak=user.study_streak,
        longest_streak=user.longest_streak,
        last_study_date=str(
            user.last_study_date) if user.last_study_date else None,
        created_at=user.created_at,
    )
