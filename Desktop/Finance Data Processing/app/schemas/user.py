from datetime import datetime
from typing import List, Optional

from pydantic import BaseModel, EmailStr, field_validator

from app.core.validators import (
    get_password_strength_message,
    get_username_format_message,
    validate_password_strength,
    validate_username_format,
)


class RoleBase(BaseModel):
    name:        str
    description: Optional[str] = None


class RoleCreate(RoleBase):
    pass


class RoleResponse(RoleBase):
    id:         int
    created_at: datetime
    updated_at: datetime

    model_config = {"from_attributes": True}


class UserBase(BaseModel):
    username: str
    email:    EmailStr

    @field_validator("username")
    @classmethod
    def check_username(cls, v):
        if not validate_username_format(v):
            raise ValueError(get_username_format_message())
        return v


class UserCreate(UserBase):
    password: str

    @field_validator("password")
    @classmethod
    def check_password(cls, v):
        if not validate_password_strength(v):
            raise ValueError(get_password_strength_message())
        return v


class UserUpdate(BaseModel):
    username:  Optional[str] = None
    email:     Optional[EmailStr] = None
    is_active: Optional[bool] = None


class UserResponse(UserBase):
    id:         int
    is_active:  bool
    created_at: datetime
    updated_at: datetime
    roles:      List[RoleResponse] = []

    model_config = {"from_attributes": True}


class LoginRequest(BaseModel):
    username: str
    password: str


class TokenResponse(BaseModel):
    access_token: str
    token_type:   str
    user:         UserResponse


class AssignRoleRequest(BaseModel):
    role_id: int