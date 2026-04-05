from typing import List

from fastapi import APIRouter, Depends, HTTPException, Request, status
from sqlalchemy.orm import Session

from app.database import get_db
from app.models.user import User
from app.schemas.user import AssignRoleRequest, UserCreate, UserResponse, UserUpdate
from app.services.user_service import UserService
from app.core.authorization import get_current_user_from_request, has_user_permission
from app.core.rbac import Permission

router = APIRouter(prefix="/users", tags=["users"])


def _require_user_admin(user: User):
    if not has_user_permission(user, Permission.ACCESS_MANAGE_USERS):
        raise HTTPException(status.HTTP_403_FORBIDDEN, detail=f"Requires: {Permission.ACCESS_MANAGE_USERS.value}")


def _require_role_admin(user: User):
    if not has_user_permission(user, Permission.ACCESS_MANAGE_ROLES):
        raise HTTPException(status.HTTP_403_FORBIDDEN, detail=f"Requires: {Permission.ACCESS_MANAGE_ROLES.value}")


def _user_or_404(result, user_id: int = None):
    if not result:
        detail = f"User {user_id} not found" if user_id else "User or role not found"
        raise HTTPException(status.HTTP_404_NOT_FOUND, detail=detail)
    return result


# ── Endpoints ──────────────────────────────────────────────────────────────────

@router.post("", response_model=UserResponse, status_code=status.HTTP_201_CREATED)
def create_user(user: UserCreate, db: Session = Depends(get_db)):
    try:
        return UserService.create_user(db, user.username, user.email, user.password)
    except ValueError as e:
        raise HTTPException(status.HTTP_400_BAD_REQUEST, detail=str(e))


@router.get("", response_model=List[UserResponse])
def list_users(
    request: Request,
    skip: int = 0,
    limit: int = 10,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user_from_request),
):
    _require_user_admin(current_user)
    return UserService.list_users(db, skip=skip, limit=limit)


@router.get("/{user_id}", response_model=UserResponse)
def get_user(
    user_id: int,
    request: Request,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user_from_request),
):
    _require_user_admin(current_user)
    return _user_or_404(UserService.get_user_by_id(db, user_id), user_id)


@router.put("/{user_id}", response_model=UserResponse)
def update_user(
    user_id: int,
    user_update: UserUpdate,
    request: Request,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user_from_request),
):
    # users can edit their own profile; admins can edit anyone's
    if current_user.id != user_id and not has_user_permission(current_user, Permission.ACCESS_MANAGE_USERS):
        raise HTTPException(status.HTTP_403_FORBIDDEN, detail="Cannot update another user's profile")

    try:
        updated = UserService.update_user(db, user_id, user_update.username, user_update.email, user_update.is_active)
    except ValueError as e:
        raise HTTPException(status.HTTP_400_BAD_REQUEST, detail=str(e))

    return _user_or_404(updated, user_id)


@router.delete("/{user_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_user(
    user_id: int,
    request: Request,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user_from_request),
):
    _require_user_admin(current_user)
    if not UserService.delete_user(db, user_id):
        raise HTTPException(status.HTTP_404_NOT_FOUND, detail=f"User {user_id} not found")


@router.post("/{user_id}/roles", response_model=UserResponse)
def assign_role(
    user_id: int,
    request_data: AssignRoleRequest,
    request: Request,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user_from_request),
):
    _require_role_admin(current_user)
    return _user_or_404(UserService.assign_role_to_user(db, user_id, request_data.role_id))


@router.delete("/{user_id}/roles/{role_id}", response_model=UserResponse)
def remove_role(
    user_id: int,
    role_id: int,
    request: Request,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user_from_request),
):
    _require_role_admin(current_user)
    return _user_or_404(UserService.remove_role_from_user(db, user_id, role_id))