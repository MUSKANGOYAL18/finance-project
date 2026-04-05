import re
from datetime import datetime
from typing import Optional

# ── Constants ──────────────────────────────────────────────────────────────────

USERNAME_PATTERN = re.compile(r"^[a-zA-Z0-9_]{3,32}$")
CATEGORY_PATTERN = re.compile(r"^[a-zA-Z0-9\s\-_/&]{1,100}$")

AMOUNT_MIN = 0.01
AMOUNT_MAX = 999_999_999.99
NOTES_MAX_LENGTH = 500

VALID_RECORD_TYPES = {"income", "expense"}

# ── Validators ─────────────────────────────────────────────────────────────────

def validate_password_strength(password: str) -> bool:
    return (
        len(password) >= 8
        and any(c.isupper() for c in password)
        and any(c.islower() for c in password)
        and any(c.isdigit() for c in password)
    )


def validate_username_format(username: str) -> bool:
    return bool(USERNAME_PATTERN.match(username))


def validate_category_format(category: str) -> bool:
    return bool(CATEGORY_PATTERN.match(category))


def validate_amount_value(amount: float) -> bool:
    return AMOUNT_MIN <= amount <= AMOUNT_MAX


def validate_record_type(record_type: str) -> bool:
    return record_type.lower() in VALID_RECORD_TYPES


def validate_date_range(start: Optional[datetime], end: Optional[datetime]) -> bool:
    if start is None or end is None:
        return True
    return start < end


def validate_amount_range(min_amount: Optional[float], max_amount: Optional[float]) -> bool:
    if min_amount is None or max_amount is None:
        return True
    return min_amount <= max_amount

# ── Error messages ─────────────────────────────────────────────────────────────

def get_password_strength_message() -> str:
    return "Password must be at least 8 characters and include an uppercase letter, a lowercase letter, and a number."


def get_username_format_message() -> str:
    return "Username must be 3–32 characters: letters, numbers, and underscores only."