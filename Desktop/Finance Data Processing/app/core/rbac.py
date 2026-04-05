from enum import Enum
from typing import Set, Optional
from dataclasses import dataclass, field


class Permission(str, Enum):
    RECORD_CREATE = "record:create"
    RECORD_READ   = "record:read"
    RECORD_UPDATE = "record:update"
    RECORD_DELETE = "record:delete"

    DASHBOARD_VIEW   = "dashboard:view"
    DASHBOARD_EXPORT = "dashboard:export"

    USER_CREATE = "user:create"
    USER_READ   = "user:read"
    USER_UPDATE = "user:update"
    USER_DELETE = "user:delete"

    ROLE_CREATE = "role:create"
    ROLE_READ   = "role:read"
    ROLE_UPDATE = "role:update"
    ROLE_DELETE = "role:delete"
    ROLE_ASSIGN = "role:assign"

    SYSTEM_ADMIN = "system:admin"


class RoleName(str, Enum):
    VIEWER  = "Viewer"
    ANALYST = "Analyst"
    ADMIN   = "Admin"


@dataclass
class RolePermissions:
    name: str
    description: str
    permissions: Set[Permission] = field(default_factory=set)


ROLE_PERMISSIONS: dict[RoleName, RolePermissions] = {
    RoleName.VIEWER: RolePermissions(
        name=RoleName.VIEWER,
        description="Read-only access to own records and dashboard.",
        permissions={
            Permission.RECORD_READ,
            Permission.DASHBOARD_VIEW,
            Permission.USER_READ,
        },
    ),
    RoleName.ANALYST: RolePermissions(
        name=RoleName.ANALYST,
        description="Can create, read, and update own records. Can export dashboard reports.",
        permissions={
            Permission.RECORD_CREATE,
            Permission.RECORD_READ,
            Permission.RECORD_UPDATE,
            Permission.DASHBOARD_VIEW,
            Permission.DASHBOARD_EXPORT,
            Permission.USER_READ,
        },
    ),
    RoleName.ADMIN: RolePermissions(
        name=RoleName.ADMIN,
        description="Full access — records, users, roles, and system settings.",
        permissions={
            Permission.RECORD_CREATE,
            Permission.RECORD_READ,
            Permission.RECORD_UPDATE,
            Permission.RECORD_DELETE,
            Permission.DASHBOARD_VIEW,
            Permission.DASHBOARD_EXPORT,
            Permission.USER_CREATE,
            Permission.USER_READ,
            Permission.USER_UPDATE,
            Permission.USER_DELETE,
            Permission.ROLE_CREATE,
            Permission.ROLE_READ,
            Permission.ROLE_UPDATE,
            Permission.ROLE_DELETE,
            Permission.ROLE_ASSIGN,
            Permission.SYSTEM_ADMIN,
        },
    ),
}


def get_role_permissions(role_name: str) -> Optional[RolePermissions]:
    for role_enum, perms in ROLE_PERMISSIONS.items():
        if role_enum.value == role_name:
            return perms
    return None


def get_permissions_for_role(role_name: str) -> Set[Permission]:
    role = get_role_permissions(role_name)
    return role.permissions if role else set()


def has_permission(role_name: str, permission: Permission) -> bool:
    return permission in get_permissions_for_role(role_name)


# ── Access control helpers ─────────────────────────────────────────────────────
# Simple functions rather than a static-method-only class.

def can_read_record(user_id: int, record_user_id: int, has_read: bool) -> bool:
    return has_read and user_id == record_user_id

def can_modify_record(user_id: int, record_user_id: int, has_update: bool) -> bool:
    return has_update and user_id == record_user_id

def can_delete_record(is_admin: bool) -> bool:
    return is_admin

def can_manage_users(is_admin: bool) -> bool:
    return is_admin

def can_assign_roles(is_admin: bool) -> bool:
    return is_admin