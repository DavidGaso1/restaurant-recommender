"""
User model for authentication system
"""

from pydantic import BaseModel, Field, EmailStr
from typing import Optional
from datetime import datetime
from enum import Enum


class AuthProvider(str, Enum):
    """Authentication provider types"""
    google = "google"
    apple = "apple"
    phone = "phone"
    email = "email"


class UserCreate(BaseModel):
    """Model for creating a new user"""
    name: str = Field(..., min_length=1, max_length=200)
    email: Optional[EmailStr] = None
    phone: Optional[str] = None
    auth_provider: AuthProvider
    provider_id: Optional[str] = None  # ID from OAuth provider
    avatar: Optional[str] = None
    password: Optional[str] = None


class UserLogin(BaseModel):
    """Model for user login"""
    email: EmailStr
    password: str


class UserResponse(BaseModel):
    """Model for user response"""
    id: str
    name: str
    email: Optional[str] = None
    phone: Optional[str] = None
    auth_provider: str
    avatar: Optional[str] = None
    created_at: Optional[str] = None
    last_login: Optional[str] = None
    
    # User preferences (from existing system)
    dietary_preferences: list[str] = []
    allergies: list[str] = []
    favorite_cuisines: list[str] = []
    disliked_ingredients: list[str] = []


class TokenResponse(BaseModel):
    """Model for authentication token response"""
    access_token: str
    token_type: str = "bearer"
    user: UserResponse


class PhoneSendOTPRequest(BaseModel):
    """Request model for sending OTP"""
    phone_number: str = Field(..., min_length=10, max_length=20)


class PhoneVerifyOTPRequest(BaseModel):
    """Request model for verifying OTP"""
    phone_number: str = Field(..., min_length=10, max_length=20)
    otp: str = Field(..., min_length=6, max_length=6)


class GoogleAuthRequest(BaseModel):
    """Request model for Google OAuth"""
    id_token: str  # Google ID token from frontend


class AppleAuthRequest(BaseModel):
    """Request model for Apple Sign In"""
    id_token: str  # Apple ID token from frontend
    user_data: Optional[dict] = None  # Optional user data from Apple


# In-memory user storage (replace with database in production)
users_db: dict[str, dict] = {}


def create_user(user_data: UserCreate) -> UserResponse:
    """
    Create a new user in the database
    
    Args:
        user_data: User creation data
        
    Returns:
        Created user response
    """
    user_id = f"{user_data.auth_provider}_{user_data.phone or user_data.email or user_data.provider_id}"
    
    # Check if user already exists
    if user_id in users_db:
        # Update last login
        users_db[user_id]['last_login'] = datetime.utcnow().isoformat()
        return UserResponse(**users_db[user_id])
    
    # Create new user
    user_dict = {
        'id': user_id,
        'name': user_data.name,
        'email': user_data.email,
        'phone': user_data.phone,
        'auth_provider': user_data.auth_provider.value,
        'avatar': user_data.avatar,
        'created_at': datetime.utcnow().isoformat(),
        'last_login': datetime.utcnow().isoformat(),
        'dietary_preferences': [],
        'allergies': [],
        'favorite_cuisines': [],
        'disliked_ingredients': []
    }
    
    users_db[user_id] = user_dict
    return UserResponse(**user_dict)


def get_user_by_id(user_id: str) -> Optional[UserResponse]:
    """
    Get user by ID
    
    Args:
        user_id: User ID
        
    Returns:
        User response or None if not found
    """
    if user_id in users_db:
        return UserResponse(**users_db[user_id])
    return None


def get_user_by_phone(phone: str) -> Optional[UserResponse]:
    """
    Get user by phone number
    
    Args:
        phone: Phone number
        
    Returns:
        User response or None if not found
    """
    for user_data in users_db.values():
        if user_data.get('phone') == phone:
            return UserResponse(**user_data)
    return None


def get_user_by_email(email: str) -> Optional[UserResponse]:
    """
    Get user by email
    
    Args:
        email: Email address
        
    Returns:
        User response or None if not found
    """
    for user_data in users_db.values():
        if user_data.get('email') == email:
            return UserResponse(**user_data)
    return None
