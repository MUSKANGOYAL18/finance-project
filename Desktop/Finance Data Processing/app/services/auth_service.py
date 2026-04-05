from sqlalchemy.orm import Session
from typing import Optional, Tuple
from app.models.user import User
from app.core.security import verify_password, create_access_token
from app.services.user_service import UserService
from datetime import timedelta


class AuthService:
    """Service for authentication operations"""

    @staticmethod
    def authenticate_user(db: Session, username: str, password: str) -> Optional[User]:
        """Authenticate a user with username and password"""
        user = UserService.get_user_by_username(db, username)
        
        if not user:
            return None
        
        # Check if user is active
        if not user.is_active:
            return None
        
        # Verify password
        if not verify_password(password, user.hashed_password):
            return None
        
        return user

    @staticmethod
    def create_access_token_for_user(user: User, expires_delta: Optional[timedelta] = None) -> str:
        """Create access token for a user"""
        data = {
            "sub": str(user.id),
            "username": user.username,
            "email": user.email
        }
        
        access_token = create_access_token(data, expires_delta)
        
        return access_token

    @staticmethod
    def get_current_user(db: Session, user_id: int) -> Optional[User]:
        """Get current user by ID"""
        return UserService.get_user_by_id(db, user_id)
