"""
Authentication utilities for JWT token management and password hashing
"""

from datetime import datetime, timedelta
from typing import Optional, Dict, Any
from jose import JWTError, jwt
import bcrypt
import os
from dotenv import load_dotenv
import secrets
import string

load_dotenv()

# JWT Configuration
JWT_SECRET_KEY = os.getenv('JWT_SECRET_KEY', secrets.token_urlsafe(32))
JWT_ALGORITHM = os.getenv('JWT_ALGORITHM', 'HS256')
JWT_EXPIRY_HOURS = int(os.getenv('JWT_EXPIRY_HOURS', '24'))

# OTP storage (in-memory for now, use Redis in production)
otp_storage: Dict[str, Dict[str, Any]] = {}


def create_access_token(data: dict, expires_delta: Optional[timedelta] = None) -> str:
    """
    Create a JWT access token
    
    Args:
        data: Data to encode in the token
        expires_delta: Optional expiration time delta
        
    Returns:
        Encoded JWT token string
    """
    to_encode = data.copy()
    
    if expires_delta:
        expire = datetime.utcnow() + expires_delta
    else:
        expire = datetime.utcnow() + timedelta(hours=JWT_EXPIRY_HOURS)
    
    to_encode.update({"exp": expire})
    encoded_jwt = jwt.encode(to_encode, JWT_SECRET_KEY, algorithm=JWT_ALGORITHM)
    
    return encoded_jwt


def verify_token(token: str) -> Optional[Dict[str, Any]]:
    """
    Verify and decode a JWT token
    
    Args:
        token: JWT token string
        
    Returns:
        Decoded token payload or None if invalid
    """
    try:
        payload = jwt.decode(token, JWT_SECRET_KEY, algorithms=[JWT_ALGORITHM])
        return payload
    except JWTError:
        return None


def hash_password(password: str) -> str:
    """Hash a password using bcrypt"""
    pwd_bytes = password.encode('utf-8')
    salt = bcrypt.gensalt()
    hashed = bcrypt.hashpw(pwd_bytes, salt)
    return hashed.decode('utf-8')


def verify_password(plain_password: str, hashed_password: str) -> bool:
    """Verify a password against its hash"""
    try:
        pwd_bytes = plain_password.encode('utf-8')
        hashed_bytes = hashed_password.encode('utf-8')
        return bcrypt.checkpw(pwd_bytes, hashed_bytes)
    except Exception:
        return False


def generate_otp(length: int = 6) -> str:
    """
    Generate a random numeric OTP
    
    Args:
        length: Length of the OTP (default: 6)
        
    Returns:
        Numeric OTP string
    """
    return ''.join(secrets.choice(string.digits) for _ in range(length))


def store_otp(phone_number: str, otp: str, expiry_minutes: int = 10) -> None:
    """
    Store OTP for a phone number with expiry time
    
    Args:
        phone_number: Phone number
        otp: OTP code
        expiry_minutes: Expiry time in minutes
    """
    expiry_time = datetime.utcnow() + timedelta(minutes=expiry_minutes)
    otp_storage[phone_number] = {
        'otp': otp,
        'expiry': expiry_time,
        'attempts': 0
    }


def verify_otp(phone_number: str, otp: str, max_attempts: int = 3) -> bool:
    """
    Verify OTP for a phone number
    
    Args:
        phone_number: Phone number
        otp: OTP code to verify
        max_attempts: Maximum verification attempts
        
    Returns:
        True if OTP is valid, False otherwise
    """
    if phone_number not in otp_storage:
        return False
    
    stored_data = otp_storage[phone_number]
    
    # Check if expired
    if datetime.utcnow() > stored_data['expiry']:
        del otp_storage[phone_number]
        return False
    
    # Check attempts
    if stored_data['attempts'] >= max_attempts:
        del otp_storage[phone_number]
        return False
    
    # Verify OTP
    if stored_data['otp'] == otp:
        del otp_storage[phone_number]
        return True
    else:
        stored_data['attempts'] += 1
        return False


def clean_expired_otps() -> None:
    """Remove expired OTPs from storage"""
    current_time = datetime.utcnow()
    expired_phones = [
        phone for phone, data in otp_storage.items()
        if current_time > data['expiry']
    ]
    
    for phone in expired_phones:
        del otp_storage[phone]
