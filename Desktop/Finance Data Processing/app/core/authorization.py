"""
Authorization utilities — role-based access control for FastAPI endpoints.
"""

from functools import wraps
from typing import Callable, List, Optional, Set
from fastapi import Depends, HTTPException, status, Request
from sqlalchemy.orm import Session
from app.database import get_db
from app.models.user import User
from app.core.rbac import Permission, has_permission, get_permissions_for_role


class AuthorizationError(Exception):
    pass


def get_current_user_from_request(
    request: Request,
    db: Session = Depends(get_db)
) -> Optional[User]:
    """
    Pull the current user from the request.

    TODO: Replace the query-param fallback with real JWT validation before going to prod.
    Right now this is fine for local testing.
    """
    # TODO: decode JWT from Authorization header
    # auth_header = request.headers.get("Authorization")

    user_id_param = request.query_params.get("user_id")
    if user_id_param:
        try:
            user = db.query(User).filter(User.id == int(user_id_param)).first()
            if user and user.is_active:
                return user
        except (ValueError, TypeError):
            pass

    raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="Not authenticated")


def get_user_roles(user: User) -> List[str]:
    return [role.name for role in user.roles]


def get_user_permissions(user: User) -> Set[Permission]:
    """Union of permissions across all of the user's roles."""
    permissions = set()
    for role in user.roles:
        permissions.update(get_permissions_for_role(role.name))
    return permissions


def has_user_permission(user: User, permission: Permission) -> bool:
    return permission in get_user_permissions(user)


def require_role(allowed_roles: List[str]):
    """
    Decorator that restricts an endpoint to users with at least one of the given roles.

    Usage:
        @router.get("/admin-only")
        @require_role(["Admin"])
        def admin_only(user: User = Depends(get_current_user_from_request)):
            ...
    """
    def decorator(func: Callable):
        @wraps(func)
        async def wrapper(*args, **kwargs):
            user: User = kwargs.get("user")
            if not user:
                raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="Not authenticated")

            user_roles = get_user_roles(user)
            if not any(r in allowed_roles for r in user_roles):
                raise HTTPException(
                    status_code=status.HTTP_403_FORBIDDEN,
                    detail=f"Requires one of these roles: {', '.join(allowed_roles)}"
                )

            import asyncio
            return await func(*args, **kwargs) if asyncio.iscoroutinefunction(func) else func(*args, **kwargs)

        return wrapper
    return decorator


def require_permission(required_permission: Permission):
    """
    Decorator that restricts an endpoint to users with a specific permission.

    Usage:
        @router.post("/records")
        @require_permission(Permission.RECORD_CREATE)
        def create_record(user: User = Depends(get_current_user_from_request)):
            ...
    """
    def decorator(func: Callable):
        @wraps(func)
        async def wrapper(*args, **kwargs):
            user: User = kwargs.get("user")
            if not user:
                raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="Not authenticated")

            if not has_user_permission(user, required_permission):
                raise HTTPException(
                    status_code=status.HTTP_403_FORBIDDEN,
                    detail=f"Missing permission: {required_permission.value}"
                )

            import asyncio
            return await func(*args, **kwargs) if asyncio.iscoroutinefunction(func) else func(*args, **kwargs)

        return wrapper
    return decorator


def require_any_permission(permissions: List[Permission]):
    """Same idea as require_permission but accepts any one of the given permissions."""
    def decorator(func: Callable):
        @wraps(func)
        async def wrapper(*args, **kwargs):
            user: User = kwargs.get("user")
            if not user:
                raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="Not authenticated")

            user_permissions = get_user_permissions(user)
            if not any(p in user_permissions for p in permissions):
                raise HTTPException(
                    status_code=status.HTTP_403_FORBIDDEN,
                    detail=f"Requires one of: {', '.join(p.value for p in permissions)}"
                )

            import asyncio
            return await func(*args, **kwargs) if asyncio.iscoroutinefunction(func) else func(*args, **kwargs)

        return wrapper
    return decorator


# ── Dependency functions ───────────────────────────────────────────────────────

def verify_record_access(
    request: Request,
    db: Session = Depends(get_db),
    user: User = Depends(get_current_user_from_request),
) -> bool:
    """
    FastAPI dependency — returns True if the user can access the requested record.
    Admins can see everything; regular users only see their own records.
    """
    if not has_user_permission(user, Permission.RECORD_READ):
        return False

    if has_user_permission(user, Permission.SYSTEM_ADMIN):
        return True

    # Non-admin: make sure they own this record
    user_id_param = request.query_params.get("user_id")
    try:
        return int(user_id_param) == user.id
    except (ValueError, TypeError):
        return False


def verify_user_management_access(
    user: User = Depends(get_current_user_from_request),
    db: Session = Depends(get_db),
) -> bool:
    return has_user_permission(user, Permission.USER_UPDATE)


def verify_role_assignment_access(
    user: User = Depends(get_current_user_from_request),
    db: Session = Depends(get_db),
) -> bool:
    return has_user_permission(user, Permission.ROLE_ASSIGN)


# ── Optional middleware skeleton ───────────────────────────────────────────────

class AuthorizationMiddleware:
    """
    Hook this in if you want to add logging or metrics around auth checks.
    Not wired up by default.
    """
    def __init__(self, app):
        self.app = app

    async def __call__(self, scope, receive, send):
        await self.app(scope, receive, send)