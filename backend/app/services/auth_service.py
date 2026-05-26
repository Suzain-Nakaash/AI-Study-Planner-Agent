"""
Auth Service — JWT Authentication Helpers (Bonus Feature)

This module handles:
    - Password hashing (using bcrypt via passlib)
    - JWT token creation and verification
    - FastAPI dependency for extracting the current user

JWT (JSON Web Tokens) work like this:
    1. User logs in with username + password
    2. Server verifies credentials and creates a signed JWT token
    3. Client sends the JWT in the Authorization header on future requests
    4. Server verifies the JWT signature to authenticate the user

Usage:
    from app.services.auth_service import get_current_user
    
    @router.get("/protected")
    async def protected_route(user: User = Depends(get_current_user)):
        return {"message": f"Hello, {user.username}!"}
"""

from datetime import datetime, timedelta
from typing import Optional

from fastapi import Depends, HTTPException, status
from fastapi.security import OAuth2PasswordBearer
from jose import JWTError, jwt
from passlib.context import CryptContext
from sqlalchemy.orm import Session

from app.config.settings import get_settings
from app.database.connection import get_db
from app.models.database_models import User
from app.utils.logger import get_logger

logger = get_logger(__name__)
settings = get_settings()


# ============================================================
# 1. Password Hashing Configuration
# ============================================================
# CryptContext handles password hashing and verification.
# bcrypt is the recommended algorithm — it's slow by design,
# making brute-force attacks impractical.
pwd_context = CryptContext(schemes=["bcrypt"], deprecated="auto")


def hash_password(password: str) -> str:
    """
    Hash a plaintext password.
    
    Uses bcrypt which adds a random salt automatically,
    so the same password produces different hashes each time.
    
    Args:
        password: Plaintext password from user registration.
    
    Returns:
        Hashed password string to store in the database.
    """
    return pwd_context.hash(password)


def verify_password(plain_password: str, hashed_password: str) -> bool:
    """
    Verify a password against its hash.
    
    Args:
        plain_password: Password provided during login.
        hashed_password: Hash stored in the database.
    
    Returns:
        True if the password matches, False otherwise.
    """
    return pwd_context.verify(plain_password, hashed_password)


# ============================================================
# 2. JWT Token Management
# ============================================================

def create_access_token(
    data: dict,
    expires_delta: Optional[timedelta] = None,
) -> str:
    """
    Create a JWT access token.
    
    The token contains:
    - "sub" (subject): Usually the username or user ID
    - "exp" (expiration): When the token becomes invalid
    - Any additional data passed in
    
    The token is signed with SECRET_KEY — only our server
    can create valid tokens, and we can verify them later.
    
    Args:
        data: Payload data (usually {"sub": username}).
        expires_delta: Custom expiration time.
    
    Returns:
        Encoded JWT token string.
    """
    to_encode = data.copy()
    
    expire = datetime.utcnow() + (
        expires_delta or timedelta(minutes=settings.ACCESS_TOKEN_EXPIRE_MINUTES)
    )
    to_encode.update({"exp": expire})
    
    encoded_jwt = jwt.encode(
        to_encode,
        settings.SECRET_KEY,
        algorithm=settings.JWT_ALGORITHM,
    )
    
    logger.debug(f"Created JWT token for: {data.get('sub', 'unknown')}")
    return encoded_jwt


def verify_token(token: str) -> Optional[str]:
    """
    Verify and decode a JWT token.
    
    Args:
        token: The JWT token string.
    
    Returns:
        The username from the token, or None if invalid.
    """
    try:
        payload = jwt.decode(
            token,
            settings.SECRET_KEY,
            algorithms=[settings.JWT_ALGORITHM],
        )
        username: str = payload.get("sub")
        if username is None:
            return None
        return username
    except JWTError as e:
        logger.warning(f"Invalid JWT token: {e}")
        return None


# ============================================================
# 3. FastAPI OAuth2 Dependency
# ============================================================

# OAuth2PasswordBearer tells FastAPI to look for the token in the
# Authorization header: "Bearer <token>"
oauth2_scheme = OAuth2PasswordBearer(tokenUrl="/api/auth/login", auto_error=False)


async def get_current_user(
    token: Optional[str] = Depends(oauth2_scheme),
    db: Session = Depends(get_db),
) -> Optional[User]:
    """
    FastAPI dependency that extracts the current user from the JWT token.
    
    This is an OPTIONAL dependency — if no token is provided, it returns None
    instead of raising an error. This allows routes to work both with and
    without authentication.
    
    For routes that REQUIRE authentication, use get_required_user instead.
    
    Usage:
        @router.get("/profile")
        async def profile(user: User = Depends(get_current_user)):
            if user is None:
                raise HTTPException(status_code=401)
            return user
    """
    if token is None:
        return None
    
    username = verify_token(token)
    if username is None:
        return None
    
    user = db.query(User).filter(User.username == username).first()
    return user


async def get_required_user(
    user: Optional[User] = Depends(get_current_user),
) -> User:
    """
    FastAPI dependency that REQUIRES authentication.
    
    Raises a 401 Unauthorized error if no valid token is provided.
    Use this for routes that must be protected.
    
    Usage:
        @router.delete("/plans/{plan_id}")
        async def delete_plan(user: User = Depends(get_required_user)):
            ...
    """
    if user is None:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Authentication required. Please provide a valid token.",
            headers={"WWW-Authenticate": "Bearer"},
        )
    return user
