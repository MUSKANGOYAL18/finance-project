from sqlalchemy.orm import Session
from typing import List, Optional
from app.models.user import Role


class RoleService:
    """Service for role operations"""

    @staticmethod
    def create_role(db: Session, name: str, description: Optional[str] = None) -> Role:
        """Create a new role"""
        # Check if role already exists
        existing_role = db.query(Role).filter(Role.name == name).first()
        
        if existing_role:
            raise ValueError(f"Role '{name}' already exists")
        
        db_role = Role(name=name, description=description)
        db.add(db_role)
        db.commit()
        db.refresh(db_role)
        
        return db_role

    @staticmethod
    def get_role_by_id(db: Session, role_id: int) -> Optional[Role]:
        """Get role by ID"""
        return db.query(Role).filter(Role.id == role_id).first()

    @staticmethod
    def get_role_by_name(db: Session, name: str) -> Optional[Role]:
        """Get role by name"""
        return db.query(Role).filter(Role.name == name).first()

    @staticmethod
    def list_roles(db: Session, skip: int = 0, limit: int = 10) -> List[Role]:
        """List all roles with pagination"""
        return db.query(Role).offset(skip).limit(limit).all()

    @staticmethod
    def update_role(
        db: Session,
        role_id: int,
        name: Optional[str] = None,
        description: Optional[str] = None
    ) -> Optional[Role]:
        """Update role information"""
        db_role = db.query(Role).filter(Role.id == role_id).first()
        
        if not db_role:
            return None
        
        if name:
            # Check if name is already taken
            existing = db.query(Role).filter(
                (Role.name == name) & (Role.id != role_id)
            ).first()
            if existing:
                raise ValueError(f"Role name '{name}' is already taken")
            db_role.name = name
        
        if description:
            db_role.description = description
        
        db.commit()
        db.refresh(db_role)
        
        return db_role

    @staticmethod
    def delete_role(db: Session, role_id: int) -> bool:
        """Delete a role"""
        db_role = db.query(Role).filter(Role.id == role_id).first()
        
        if not db_role:
            return False
        
        db.delete(db_role)
        db.commit()
        
        return True
