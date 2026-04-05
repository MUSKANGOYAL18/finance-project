class AppException(Exception):
    def __init__(self, message: str, status_code: int = 500):
        self.message = message
        self.status_code = status_code
        super().__init__(message)


class ValidationError(AppException):
    def __init__(self, message: str, field: str = None):
        self.field = field
        super().__init__(message, status_code=400)


class ResourceNotFound(AppException):
    def __init__(self, resource_type: str, resource_id: int = None):
        message = f"{resource_type} not found"
        if resource_id:
            message += f" with ID {resource_id}"
        super().__init__(message, status_code=404)


class DuplicateResource(AppException):
    def __init__(self, resource_type: str, identifier: str):
        super().__init__(f"{resource_type} already exists: {identifier}", status_code=409)


class AuthenticationError(AppException):
    def __init__(self, message: str = "Authentication failed"):
        super().__init__(message, status_code=401)


class AuthorizationError(AppException):
    def __init__(self, message: str = "Insufficient permissions"):
        super().__init__(message, status_code=403)


class BusinessLogicError(AppException):
    def __init__(self, message: str):
        super().__init__(message, status_code=400)


# ── Validation subclasses ──────────────────────────────────────────────────────

class InvalidDateRange(ValidationError):
    def __init__(self, start_date, end_date):
        super().__init__(
            f"Start date must be before end date. Got start={start_date}, end={end_date}",
            field="date_range",
        )


class InvalidAmountRange(ValidationError):
    def __init__(self, min_amount, max_amount):
        super().__init__(
            f"Min amount must be <= max amount. Got min={min_amount}, max={max_amount}",
            field="amount_range",
        )


class NegativeAmountError(ValidationError):
    def __init__(self, amount: float):
        super().__init__(f"Amount cannot be negative. Got: {amount}", field="amount")


class WeakPasswordError(ValidationError):
    def __init__(self):
        super().__init__(
            "Password must be at least 8 characters and include an uppercase letter, "
            "a lowercase letter, and a digit.",
            field="password",
        )


class InvalidEnumValue(ValidationError):
    def __init__(self, field_name: str, value: str, valid_values: list):
        super().__init__(
            f"Invalid {field_name} '{value}'. Must be one of: {', '.join(valid_values)}",
            field=field_name,
        )