## Validation and Error Handling Implementation

This document outlines the comprehensive validation and error handling system implemented in the Finance Data Processing API.

---

## 1. Custom Exception Hierarchy

### Location: `app/core/exceptions.py`

A semantic exception hierarchy provides meaningful error types for different error scenarios:

```
AppException (base)
├── ValidationError
│   ├── InvalidDateRange
│   ├── InvalidAmountRange
│   ├── NegativeAmountError
│   └── WeakPasswordError
├── ResourceNotFound
├── DuplicateResource
├── AuthenticationError
├── AuthorizationError
└── BusinessLogicError
```

**Each exception includes:**
- Appropriate HTTP status code (400, 401, 403, 404, 409, 500)
- User-friendly error message
- Optional field name for validation errors
- Semantically meaningful error type for clients

---

## 2. Validation Rules & Utilities

### Location: `app/core/validators.py`

Centralized validation functions enforce consistent business rules:

#### Password Validation
- **Minimum length**: 8 characters
- **Requirements**: At least one uppercase, one lowercase, one digit
- **Used by**: UserCreate schema, auth service

#### Username Validation
- **Length**: 3-32 characters
- **Format**: Alphanumeric + underscore only
- **Pattern**: `^[a-zA-Z0-9_]{3,32}$`

#### Amount Validation
- **Minimum**: 0.01
- **Maximum**: 999,999,999.99
- **Validation**: Positive, within range

#### Date Range Validation
- Ensures start_date < end_date
- Validates cross-field relationships

#### Amount Range Validation
- Ensures min_amount <= max_amount
- Prevents logically invalid filters

#### Category Validation
- **Length**: 1-100 characters
- **Format**: Alphanumeric, spaces, hyphens, underscores, slashes, ampersands
- **Pattern**: `^[a-zA-Z0-9\s\-_/&]{1,100}$`

---

## 3. Pydantic Schema Validations

### UserCreate Schema
```python
@field_validator('username')
def validate_username(cls, v):
    if not validate_username_format(v):
        raise ValueError(get_username_format_message())
    return v

@field_validator('password')
def validate_password(cls, v):
    if not validate_password_strength(v):
        raise ValueError(get_password_strength_message())
    return v
```

**Errors returned (400 Bad Request):**
- Username must be 3-32 characters with only letters, numbers, underscores
- Password must contain: 8+ chars, uppercase, lowercase, digit

### FinancialRecordCreate Schema
```python
amount: float = Field(..., gt=0)  # Must be > 0
category: str = Field(..., min_length=1, max_length=100)
notes: Optional[str] = Field(None, max_length=500)
```

**Automatically validated by Pydantic:**
- Amount > 0
- Category 1-100 characters
- Notes ≤ 500 characters

### RecordFilterParams Schema
```python
@field_validator('end_date')
def validate_end_date(cls, v, info):
    start_date = info.data.get('start_date')
    if start_date and v and start_date >= v:
        raise ValueError("End date must be after start date")
    return v

@field_validator('max_amount')
def validate_max_amount(cls, v, info):
    min_amount = info.data.get('min_amount')
    if min_amount is not None and v is not None and min_amount > v:
        raise ValueError("Max amount must be >= min amount")
    return v
```

**Errors returned (422 Unprocessable Entity):**
- End date must be after start date
- Max amount must be >= min amount

---

## 4. Service Layer Validation

### Location: `app/services/financial_record_service.py`

Services validate business logic before database operations:

#### FinancialRecordService.create_record()
Validates:
1. ✅ Amount > 0 (raises `NegativeAmountError` if ≤ 0)
2. ✅ Amount in valid range (raises `ValidationError` if out of bounds)
3. ✅ Record type is "income" or "expense" (raises `InvalidEnumValue` if not)
4. ✅ Category not empty (raises `ValidationError` if empty)
5. ✅ Category ≤ 100 chars (raises `ValidationError` if too long)
6. ✅ Notes ≤ 500 chars (raises `ValidationError` if too long)

**Error Status Codes:**
- 400: All validation errors above

#### FinancialRecordService.filter_records()
Validates:
1. ✅ start_date < end_date (raises `InvalidDateRange`)
2. ✅ min_amount <= max_amount (raises `InvalidAmountRange`)
3. ✅ Amounts not negative (raises `ValidationError`)
4. ✅ Record type valid if provided (raises `InvalidEnumValue`)

**Error Status Codes:**
- 400: All validation errors above

#### FinancialRecordService.update_record()
All same validations as create, plus:
1. ✅ Record exists and belongs to user (raises `ResourceNotFound`)

**Error Status Codes:**
- 400: Validation errors
- 404: Record not found

---

## 5. Router Endpoint Error Handling

### Authorization & Authentication Errors
All endpoints check permissions and return appropriate errors:

```python
# Authorization failure
if not has_user_permission(user, Permission.RECORD_READ):
    raise HTTPException(
        status_code=403,
        detail="User does not have permission to read records. Requires: records:read"
    )

# Returns 403 Forbidden with permission requirements
```

### Resource Not Found Errors
Endpoints verify resources exist:

```python
db_record = FinancialRecordService.get_record_by_id(db, record_id, user.id)
if not db_record:
    raise HTTPException(
        status_code=404,
        detail=f"Record with ID {record_id} not found or access denied"
    )
```

### Input Validation Errors
Pydantic automatically handles field validation:

```python
@router.post("/records")
def create_record(
    record: FinancialRecordCreate,  # Pydantic validates here
    user: User = Depends(get_current_user_from_request)
):
    # If validation fails, Pydantic raises RequestValidationError (422)
    pass
```

---

## 6. Global Exception Handlers

### Location: `main.py`

#### AppException Handler
Catches all custom application exceptions:
```python
@app.exception_handler(AppException)
async def app_exception_handler(request, exc: AppException):
    return JSONResponse(
        status_code=exc.status_code,
        content={
            "detail": exc.message,
            "error_type": exc.__class__.__name__,
            "status_code": exc.status_code
        }
    )
```

**Returns:**
- Status code from exception (400, 401, 403, 404, 409)
- Error message
- Error type name for client identification

#### Pydantic Validation Error Handler
Provides detailed validation feedback:
```python
@app.exception_handler(RequestValidationError)
async def validation_exception_handler(request, exc: RequestValidationError):
    return JSONResponse(
        status_code=422,
        content={
            "detail": "Validation error",
            "errors": [
                {
                    "field": "amount",
                    "message": "ensure this value is greater than 0",
                    "type": "value_error.number.not_gt"
                },
                # ... more errors
            ]
        }
    )
```

**Returns:**
- 422 Unprocessable Entity
- Detailed error list with field names and types
- Helps clients identify exact validation issues

#### Generic Exception Handler
Catches unexpected errors without exposing internals:
```python
@app.exception_handler(Exception)
async def general_exception_handler(request, exc: Exception):
    return JSONResponse(
        status_code=500,
        content={
            "detail": "An unexpected error occurred. Please contact support.",
            "error_type": "InternalServerError",
            "status_code": 500
        }
    )
```

**Returns:**
- 500 Internal Server Error
- Generic message (doesn't expose internal details)
- Error type for monitoring

---

## 7. Error Response Examples

### Example 1: Invalid Password (400 Bad Request)
**Request:**
```bash
POST /api/v1/users
{
  "username": "john_doe",
  "email": "john@example.com",
  "password": "weak"  # Too short, no uppercase, no digits
}
```

**Response:**
```json
{
  "detail": "Validation error",
  "errors": [
    {
      "field": "password",
      "message": "Password must contain: at least 8 characters, at least one uppercase letter, at least one lowercase letter, at least one number",
      "type": "value_error"
    }
  ],
  "status_code": 422
}
```

### Example 2: Invalid Amount Range (400 Bad Request)
**Request:**
```bash
GET /api/v1/records/filter/search?min_amount=100&max_amount=50
```

**Response:**
```json
{
  "detail": "Max amount must be greater than or equal to min amount. Got min=100, max=50",
  "error_type": "InvalidAmountRange",
  "status_code": 400
}
```

### Example 3: Record Not Found (404 Not Found)
**Request:**
```bash
GET /api/v1/records/99999
```

**Response:**
```json
{
  "detail": "Financial record not found with ID 99999",
  "error_type": "ResourceNotFound",
  "status_code": 404
}
```

### Example 4: Invalid Date Range (400 Bad Request)
**Request:**
```bash
GET /api/v1/records/filter/search?start_date=2026-12-31&end_date=2026-01-01
```

**Response:**
```json
{
  "detail": "Start date must be before end date. Got start=2026-12-31, end=2026-01-01",
  "error_type": "InvalidDateRange",
  "status_code": 400
}
```

### Example 5: Insufficient Permissions (403 Forbidden)
**Request:**
```bash
GET /api/v1/records
# User with "viewer" role (no record:read permission)
```

**Response:**
```json
{
  "detail": "User does not have permission to read records. Requires: records:read",
  "error_type": "AuthorizationError",
  "status_code": 403
}
```

### Example 6: Authentication Failed (401 Unauthorized)
**Request:**
```bash
POST /api/v1/auth/login
{
  "username": "john_doe",
  "password": "wrongpassword"
}
```

**Response:**
```json
{
  "detail": "Invalid username or password",
  "error_type": "AuthenticationError",
  "status_code": 401
}
```

### Example 7: Negative Amount (400 Bad Request)
**Request:**
```bash
POST /api/v1/records
{
  "amount": -50,
  "record_type": "expense",
  "category": "Food",
  "date": "2026-04-01"
}
```

**Response:**
```json
{
  "detail": "Amount cannot be negative. Got: -50",
  "error_type": "NegativeAmountError",
  "status_code": 400
}
```

---

## 8. Status Codes Summary

| Status | Meaning | When Used |
|--------|---------|-----------|
| **200** | OK | Successful GET/POST/PUT on existing resources |
| **201** | Created | Successful POST creating new resource |
| **204** | No Content | Successful DELETE |
| **400** | Bad Request | Invalid input, validation failed, business logic violated |
| **401** | Unauthorized | Authentication required or failed |
| **403** | Forbidden | Authenticated but lacks required permissions |
| **404** | Not Found | Resource doesn't exist |
| **409** | Conflict | Duplicate resource (e.g., username already exists) |
| **422** | Unprocessable | Pydantic validation failed (detailed field errors) |
| **500** | Server Error | Unexpected internal error |

---

## 9. Input Validation Checklist

### For Each Endpoint, Validated:

✅ **Authentication**
- User is authenticated
- Token is valid

✅ **Authorization**
- User has required permission
- User owns the resource (where applicable)

✅ **Input Format**
- Request body is valid JSON
- Required fields present
- Field types correct
- Field values within constraints

✅ **Business Logic**
- Values make logical sense (e.g., start_date < end_date)
- Resource exists
- No duplicate conflicts

✅ **Error Response**
- Appropriate HTTP status code
- User-friendly error message
- Error type for client parsing
- Optional: Specific field information

---

## 10. Protection Against Invalid Operations

### Operation: Create Financial Record
✅ Validates amount > 0
✅ Validates record_type is income/expense
✅ Validates category not empty
✅ Prevents negative amounts
✅ Returns 400 with specific field error

### Operation: Filter Records
✅ Validates date range (start < end)
✅ Validates amount range (min <= max)
✅ Prevents negative filter amounts
✅ Validates enum values
✅ Returns 400 with specific error

### Operation: Update Record
✅ Validates record exists
✅ Validates user ownership
✅ Same validations as create
✅ Returns 404 if not found
✅ Returns 403 if unauthorized

### Operation: Create User
✅ Validates username format (3-32 chars, alphanumeric_)
✅ Validates strength (8+ chars, uppercase, lowercase, digit)
✅ Validates email format
✅ Prevents duplicate usernames/emails
✅ Returns 400 or 409 as appropriate

---

## Summary

This implementation demonstrates a production-grade validation and error handling system:

1. **Semantic Exceptions**: Meaningful error types with appropriate status codes
2. **Multi-Layer Validation**: Schema, service, and endpoint validation
3. **User-Friendly Errors**: Clear messages, specific field information
4. **Comprehensive Coverage**: Input, authorization, business logic, resource validation
5. **Global Error Handlers**: Consistent error response format
6. **Proper Status Codes**: 400/401/403/404/422/500 used appropriately
7. **Protection**: Invalid operations prevented with validation at multiple layers
