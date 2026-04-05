from sqlalchemy.orm import Session
from typing import List, Optional
from app.models.user import User, Role, user_role_association
from app.core.security import hash_password, verify_password, create_access_token
from datetime import timedelta


class UserService:
    """Service for user operations"""

    @staticmethod
    def create_user(db: Session, username: str, email: str, password: str) -> User:
        """Create a new user"""
        # Check if user already exists
        existing_user = db.query(User).filter(
            (User.username == username) | (User.email == email)
        ).first()
        
        if existing_user:
            raise ValueError(f"User with username '{username}' or email '{email}' already exists")
        
        # Hash password
        hashed_password = hash_password(password)
        
        # Create user
        db_user = User(
            username=username,
            email=email,
            hashed_password=hashed_password
        )
        
        db.add(db_user)
        db.commit()
        db.refresh(db_user)
        
        return db_user

    @staticmethod
    def get_user_by_id(db: Session, user_id: int) -> Optional[User]:
        """Get user by ID"""
        return db.query(User).filter(User.id == user_id).first()

    @staticmethod
    def get_user_by_username(db: Session, username: str) -> Optional[User]:
        """Get user by username"""
        return db.query(User).filter(User.username == username).first()

    @staticmethod
    def get_user_by_email(db: Session, email: str) -> Optional[User]:
        """Get user by email"""
        return db.query(User).filter(User.email == email).first()

    @staticmethod
    def list_users(db: Session, skip: int = 0, limit: int = 10) -> List[User]:
        """List all users with pagination"""
        return db.query(User).offset(skip).limit(limit).all()

    @staticmethod
    def update_user(
        db: Session,
        user_id: int,
        username: Optional[str] = None,
        email: Optional[str] = None,
        is_active: Optional[bool] = None
    ) -> Optional[User]:
        """Update user information"""
        db_user = db.query(User).filter(User.id == user_id).first()
        
        if not db_user:
            return None
        
        if username:
            # Check if username is already taken
            existing = db.query(User).filter(
                (User.username == username) & (User.id != user_id)
            ).first()
            if existing:
                raise ValueError(f"Username '{username}' is already taken")
            db_user.username = username
        
        if email:
            # Check if email is already taken
            existing = db.query(User).filter(
                (User.email == email) & (User.id != user_id)
            ).first()
            if existing:
                raise ValueError(f"Email '{email}' is already in use")
            db_user.email = email
        
        if is_active is not None:
            db_user.is_active = is_active
        
        db.commit()
        db.refresh(db_user)
        
        return db_user

    @staticmethod
    def delete_user(db: Session, user_id: int) -> bool:
        """Delete a user"""
        db_user = db.query(User).filter(User.id == user_id).first()
        
        if not db_user:
            return False
        
        db.delete(db_user)
        db.commit()
        
        return True

    @staticmethod
    def assign_role_to_user(db: Session, user_id: int, role_id: int) -> Optional[User]:
        """Assign a role to a user"""
        db_user = db.query(User).filter(User.id == user_id).first()
        db_role = db.query(Role).filter(Role.id == role_id).first()
        
        if not db_user or not db_role:
            return None
        
        # Check if user already has this role
        if db_role not in db_user.roles:
            db_user.roles.append(db_role)
            db.commit()
            db.refresh(db_user)
        
        return db_user

    @staticmethod
    def remove_role_from_user(db: Session, user_id: int, role_id: int) -> Optional[User]:
        """Remove a role from a user"""
        db_user = db.query(User).filter(User.id == user_id).first()
        db_role = db.query(Role).filter(Role.id == role_id).first()
        
        if not db_user or not db_role:
            return None
        
        if db_role in db_user.roles:
            db_user.roles.remove(db_role)
            db.commit()
            db.refresh(db_user)
        
        return db_user

    @staticmethod
    def get_user_roles(db: Session, user_id: int) -> List[Role]:
        """Get all roles for a user"""
        db_user = db.query(User).filter(User.id == user_id).first()
        
        if not db_user:
            return []
        
        return db_user.roles

    @staticmethod
    def has_role(db: Session, user_id: int, role_name: str) -> bool:
        """Check if user has a specific role"""
        db_user = db.query(User).filter(User.id == user_id).first()
        
        if not db_user:
            return False
        
        return any(role.name == role_name for role in db_user.roles)
