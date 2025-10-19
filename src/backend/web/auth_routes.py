from fastapi import APIRouter, HTTPException, status
from pydantic import BaseModel
from datetime import timedelta
from backend.model.user import User
from backend.data.user_data import create_user, get_user_by_email
from backend.auth.oauth2 import create_access_token, ACCESS_TOKEN_EXPIRE_MINUTES
from logger import logger
import hashlib
import secrets

# Password hashing using SHA256 with salt
def _generate_salt() -> str:
    """Generate a random salt"""
    return secrets.token_hex(16)

# Pydantic models for auth
class LoginRequest(BaseModel):
    email: str
    password: str

class RegisterRequest(BaseModel):
    username: str
    email: str
    password: str
    is_active: bool = True

class TokenResponse(BaseModel):
    access_token: str
    token_type: str
    user: dict

router = APIRouter(prefix="/auth", tags=["Authentication"])

def hash_password(password: str) -> str:
    """Hash a password using SHA256 with salt"""
    # Generate a random salt
    salt = _generate_salt()
    # Combine password and salt, then hash
    password_with_salt = f"{salt}{password}".encode('utf-8')
    hashed = hashlib.sha256(password_with_salt).hexdigest()
    # Return salt:hash format so we can verify later
    return f"{salt}:{hashed}"

def verify_password(plain_password: str, hashed_password: str) -> bool:
    """Verify a plain password against a hashed password"""
    try:
        # Split the stored hash to get salt and hash
        salt, stored_hash = hashed_password.split(':', 1)
        # Hash the provided password with the same salt
        password_with_salt = f"{salt}{plain_password}".encode('utf-8')
        computed_hash = hashlib.sha256(password_with_salt).hexdigest()
        # Compare the hashes
        return computed_hash == stored_hash
    except Exception:
        return False

@router.post("/login", response_model=TokenResponse)
async def login(request: LoginRequest):
    """
    Login endpoint to authenticate user and get JWT token
    """
    logger.info(f"Login attempt for email: {request.email}")
    
    try:
        user = get_user_by_email(request.email)
        
        if not user or not verify_password(request.password, user.password):
            logger.warning(f"Failed login attempt for email: {request.email}")
            raise HTTPException(
                status_code=status.HTTP_401_UNAUTHORIZED,
                detail="Incorrect email or password",
                headers={"WWW-Authenticate": "Bearer"},
            )
        
        if not user.is_active:
            logger.warning(f"Login attempt for inactive user: {request.email}")
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail="User account is inactive"
            )
        
        # Create access token
        access_token_expires = timedelta(minutes=ACCESS_TOKEN_EXPIRE_MINUTES)
        access_token = create_access_token(
            data={"sub": user.username},
            expires_delta=access_token_expires
        )
        
        logger.info(f"User {user.username} logged in successfully")
        
        return {
            "access_token": access_token,
            "token_type": "bearer",
            "user": {
                "id": user.id,
                "username": user.username,
                "email": user.email,
                "is_active": user.is_active
            }
        }
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Login error: {str(e)}")
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Login failed"
        )

@router.post("/register", response_model=TokenResponse)
async def register(request: RegisterRequest):
    """
    Register endpoint to create a new user
    """
    logger.info(f"Registration attempt for email: {request.email}")
    
    try:
        # Check if user already exists
        existing_user = get_user_by_email(request.email)
        if existing_user:
            logger.warning(f"Registration failed - email already exists: {request.email}")
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Email already registered"
            )
        
        # Hash password
        hashed_password = hash_password(request.password)
        
        # Create new user
        new_user = User(
            id=None,  # Will be auto-generated
            username=request.username,
            email=request.email,
            password=hashed_password,
            is_active=request.is_active
        )
        
        created_user = create_user(new_user)
        logger.info(f"User registered successfully: {request.email}")
        
        # Create access token
        access_token_expires = timedelta(minutes=ACCESS_TOKEN_EXPIRE_MINUTES)
        access_token = create_access_token(
            data={"sub": created_user.username},
            expires_delta=access_token_expires
        )
        
        return {
            "access_token": access_token,
            "token_type": "bearer",
            "user": {
                "id": created_user.id,
                "username": created_user.username,
                "email": created_user.email,
                "is_active": created_user.is_active
            }
        }
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Registration failed for {request.email}: {str(e)}")
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=f"Registration failed: {str(e)}"
        )
