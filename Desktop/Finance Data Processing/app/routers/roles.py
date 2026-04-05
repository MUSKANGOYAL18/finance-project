from typing import List

from fastapi import APIRouter, Depends, HTTPException, Request, status
from sqlalchemy.orm import Session

from app.database import get_db
from app.models.user import User
from app.schemas.user import RoleCreate, RoleResponse
from app.services.role_service import RoleService
from app.core.authorization import get_current_user_from_request, has_user_permission
from app.core.rbac import Permission

router = APIRouter(prefix="/roles", tags=["roles"])


def _require_role_admin(user: User):
    if not has_user_permission(user, Permission.ACCESS_MANAGE_ROLES):
        raise HTTPException(status.HTTP_403_FORBIDDEN, detail=f"Requires: {Permission.ACCESS_MANAGE_ROLES.value}")


def _get_role_or_404(db: Session, role_id: int):
    role = RoleService.get_role_by_id(db, role_id)
    if not role:
        raise HTTPException(status.HTTP_404_NOT_FOUND, detail=f"Role {role_id} not found")
    return role


# ── Endpoints ──────────────────────────────────────────────────────────────────

@router.post("", response_model=RoleResponse, status_code=status.HTTP_201_CREATED)
def create_role(
    role: RoleCreate,
    request: Request,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user_from_request),
):
    _require_role_admin(current_user)
    try:
        return RoleService.create_role(db, role.name, role.description)
    except ValueError as e:
        raise HTTPException(status.HTTP_400_BAD_REQUEST, detail=str(e))


@router.get("", response_model=List[RoleResponse])
def list_roles(
    request: Request,
    skip: int = 0,
    limit: int = 10,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user_from_request),
):
    _require_role_admin(current_user)
    return RoleService.list_roles(db, skip=skip, limit=limit)


@router.get("/{role_id}", response_model=RoleResponse)
def get_role(
    role_id: int,
    request: Request,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user_from_request),
):
    _require_role_admin(current_user)
    return _get_role_or_404(db, role_id)


@router.put("/{role_id}", response_model=RoleResponse)
def update_role(
    role_id: int,
    role: RoleCreate,
    request: Request,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user_from_request),
):
    _require_role_admin(current_user)
    try:
        updated = RoleService.update_role(db, role_id, role.name, role.description)
    except ValueError as e:
        raise HTTPException(status.HTTP_400_BAD_REQUEST, detail=str(e))
    if not updated:
        raise HTTPException(status.HTTP_404_NOT_FOUND, detail=f"Role {role_id} not found")
    return updated


@router.delete("/{role_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_role(
    role_id: int,
    request: Request,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user_from_request),
):
    _require_role_admin(current_user)
    if not RoleService.delete_role(db, role_id):
        raise HTTPException(status.HTTP_404_NOT_FOUND, detail=f"Role {role_id} not found")