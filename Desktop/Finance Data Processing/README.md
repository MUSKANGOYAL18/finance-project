# Finance Dashboard Backend - Production-Ready Finance Data Processing

A production-grade backend for managing financial records with enterprise-level role-based access control (RBAC), comprehensive validation, and multi-layer error handling. This implementation demonstrates core user and role management, authorization, validation, and data persistence patterns suitable for production deployment.

## Tech Stack

- **Framework**: FastAPI (async)
- **Database**: SQLite (local development) / PostgreSQL (production-ready)
- **Authentication**: JWT with Bcrypt password hashing
- **ORM**: SQLAlchemy 2.0.23 with declarative models
- **Validation**: Pydantic v2 with custom validators
- **Error Handling**: Custom exception hierarchy with semantic types
- **Testing**: pytest (future)

## Key Features

✅ **Role-Based Access Control (RBAC)** - Fine-grained permissions system  
✅ **Multi-Layer Validation** - Pydantic schemas, service layer, endpoint guards  
✅ **Custom Exception Hierarchy** - Semantic errors with proper HTTP status codes  
✅ **Audit Logging** - Track user actions and data modifications  
✅ **Soft Deletes** - Safe data retention with logical deletion  
✅ **Production-Ready Database** - SQLite (dev) / PostgreSQL (prod) with migration path  
✅ **Database Utilities** - Inspection, backup, and management tools  

## Project Structure

```
├── app/
│   ├── core/                          # Core configurations and utilities
│   │   ├── config.py                  # Application settings & env vars
│   │   ├── security.py                # JWT & password hashing utilities
│   │   ├── rbac.py                    # Role-based access control
│   │   ├── authorization.py           # Permission checks & decorators
│   │   ├── exceptions.py              # Custom exception classes
│   │   └── validators.py              # Reusable validation functions
│   ├── models/                        # SQLAlchemy ORM models
│   │   ├── user.py                    # User, Role, many-to-many association
│   │   └── financial_record.py        # FinancialRecord with indexes
│   ├── schemas/                       # Pydantic validation schemas
│   │   ├── user.py                    # User/Role request/response schemas
│   │   ├── financial_record.py        # FinancialRecord schemas
│   │   └── dashboard.py               # Dashboard/analytics schemas
│   ├── services/                      # Business logic layer
│   │   ├── user_service.py            # User operations with validation
│   │   ├── role_service.py            # Role operations
│   │   ├── auth_service.py            # Authentication logic
│   │   ├── financial_record_service.py # Record operations with audit
│   │   └── dashboard_service.py       # Analytics & reporting
│   ├── routers/                       # API route handlers (with auth)
│   │   ├── auth.py                    # Authentication endpoints
│   │   ├── users.py                   # User management (secured)
│   │   ├── roles.py                   # Role management (secured)
│   │   ├── financial_records.py       # Record CRUD (secured)
│   │   └── dashboard.py               # Analytics endpoints (secured)
│   └── database.py                    # Database configuration & session mgmt
├── main.py                            # FastAPI app with exception handlers
├── requirements.txt                   # Project dependencies
├── .env                               # Environment variables (development)
├── .env.example                       # Environment template
├── db_utils.py                        # Database utility script
├── finance_data.db                    # SQLite database (development)
├── README.md                          # This file
├── VALIDATION_AND_ERROR_HANDLING.md   # Validation & error system docs
├── DATA_PERSISTENCE.md                # Database architecture & migration
└── DASHBOARD_API_REFERENCE.md         # API endpoint documentation
```

## Quick Start

### 1. Prerequisites
- **Python**: 3.9+
- **pip**: Python package manager
- **PostgreSQL**: *(optional, for production deployment)*

### 2. Clone & Setup Environment

```bash
# Create and activate virtual environment
python -m venv venv

# Windows
venv\Scripts\activate

# macOS/Linux
source venv/bin/activate
```

### 3. Install Dependencies

```bash
pip install -r requirements.txt
```

### 4. Configure Environment

Copy `.env.example` to `.env` and review settings:

```bash
cp .env.example .env
```

Edit `.env` with your configuration (see [Environment Variables](#environment-variables) section below).

### 5. Run the Application

```bash
# Development server with auto-reload
python -m uvicorn main:app --reload --host 0.0.0.0 --port 8000
```

The API will be available at:
- **Swagger UI**: http://localhost:8000/docs
- **ReDoc**: http://localhost:8000/redoc
- **OpenAPI JSON**: http://localhost:8000/openapi.json

## Development Guide

### Running Locally

```bash
# Activate virtual environment first
# Windows: venv\Scripts\activate
# macOS/Linux: source venv/bin/activate

# Start development server
python -m uvicorn main:app --reload --port 8000

# In another terminal, use the database utility
python db_utils.py info              # Check database status
python db_utils.py users             # List all users with roles
python db_utils.py records           # List financial records
```

### Database Management

The `db_utils.py` script provides database inspection and management:

```bash
# View database statistics
python db_utils.py info

# View complete schema
python db_utils.py schema

# List users and their roles
python db_utils.py users

# List financial records (with optional filtering)
python db_utils.py records
python db_utils.py records --user-id=1
python db_utils.py records --category=income
python db_utils.py records --date-from=2024-01-01 --date-to=2024-12-31

# Initialize database tables
python db_utils.py create

# Backup database
python db_utils.py backup

# Reset database (warning: deletes all data)
python db_utils.py reset

# Clean up backup files
python db_utils.py clean

# Display help
python db_utils.py help
```

### Environment Variables

Create a `.env` file in the project root with the following variables:

```bash
# Database Configuration
DATABASE_URL=sqlite:///./finance_data.db
# For PostgreSQL: postgresql://user:password@localhost:5432/finance_db

# JWT Configuration
SECRET_KEY=your-secret-key-change-this-in-production
ALGORITHM=HS256
ACCESS_TOKEN_EXPIRE_MINUTES=30

# Application Settings
DEBUG=True
ENVIRONMENT=development
LOG_LEVEL=INFO
```

**Important**: 
- Change `SECRET_KEY` to a strong random value in production
- Use environment-specific `.env` files for different deployments
- Never commit `.env` to version control

### Testing

Tests cover authorization, validation, and API endpoints (framework setup complete):

```bash
# Install test dependencies
pip install pytest pytest-asyncio httpx

# Run all tests
pytest

# Run with verbose output
pytest -v

# Run specific test file
pytest tests/test_authorization.py

# Run tests with coverage
pytest --cov=app --cov-report=html
```

## API Endpoints

### Authentication (`/api/v1/auth`)

| Method | Endpoint | Description |
|--------|----------|-------------|
| POST | `/auth/login` | Authenticate and receive JWT token |
| POST | `/auth/refresh` | Refresh access token |
| POST | `/auth/logout` | Invalidate token |

### Users (`/api/v1/users`) - *Requires ACCESS_MANAGE_USERS*

| Method | Endpoint | Description |
|--------|----------|-------------|
| GET | `/users` | List all users |
| POST | `/users` | Create new user |
| GET | `/users/{id}` | Get user details |
| PUT | `/users/{id}` | Update user |
| DELETE | `/users/{id}` | Soft delete user |

### Roles (`/api/v1/roles`) - *Requires ACCESS_MANAGE_ROLES*

| Method | Endpoint | Description |
|--------|----------|-------------|
| GET | `/roles` | List all roles |
| POST | `/roles` | Create new role |
| GET | `/roles/{id}` | Get role details |
| PUT | `/roles/{id}` | Update role |
| DELETE | `/roles/{id}` | Delete role |

### Financial Records (`/api/v1/records`) - *Requires RECORD_READ/WRITE*

| Method | Endpoint | Description |
|--------|----------|-------------|
| GET | `/records` | List records (filtered by permissions) |
| POST | `/records` | Create new record |
| GET | `/records/{id}` | Get record details |
| PUT | `/records/{id}` | Update record |
| DELETE | `/records/{id}` | Delete record |

### Dashboard/Analytics (`/api/v1/dashboard`) - *Requires ANALYTICS_READ*

| Method | Endpoint | Description |
|--------|----------|-------------|
| GET | `/dashboard/summary` | Financial summary |
| GET | `/dashboard/monthly-summary` | Monthly breakdown |
| GET | `/dashboard/category-breakdown` | Spending by category |
| GET | `/dashboard/trends` | Time-based trends |

**Note**: See [DASHBOARD_API_REFERENCE.md](DASHBOARD_API_REFERENCE.md) for detailed endpoint documentation.

## Authentication & Authorization

### Login Flow

```bash
# 1. Get JWT token
curl -X POST "http://localhost:8000/api/v1/auth/login" \
  -H "Content-Type: application/json" \
  -d '{"username":"admin","password":"password123"}'

# Response:
# {"access_token":"eyJ0eXAiOiJKV1QiLCJhbGc...","token_type":"bearer"}

# 2. Use token in subsequent requests
curl -X GET "http://localhost:8000/api/v1/records" \
  -H "Authorization: Bearer eyJ0eXAiOiJKV1QiLCJhbGc..."
```

### Role-Based Access Control (RBAC)

The system uses permissions assigned to roles:

| Permission | Description |
|------------|-------------|
| `RECORD_CREATE` | Create financial records |
| `RECORD_READ` | Read financial records |
| `RECORD_UPDATE` | Update financial records |
| `RECORD_DELETE` | Delete financial records |
| `ANALYTICS_READ` | Access dashboard analytics |
| `ACCESS_MANAGE_USERS` | Manage users |
| `ACCESS_MANAGE_ROLES` | Manage roles |
| `AUDIT_READ` | View audit logs |

Users inherit permissions from their assigned roles. Access is checked on every protected endpoint.

## Production Deployment

### 1. Environment Setup

Create `.env.production`:

```bash
DATABASE_URL=postgresql://user:password@db.example.com:5432/finance_prod
SECRET_KEY=generate-using-secrets-module-in-python
ALGORITHM=HS256
ACCESS_TOKEN_EXPIRE_MINUTES=15
DEBUG=False
ENVIRONMENT=production
LOG_LEVEL=WARNING
```

### 2. Switch to PostgreSQL

Update `DATABASE_URL` to PostgreSQL connection string. The ORM automatically handles database differences:

```bash
# See Data Persistence Migration guide
cat DATA_PERSISTENCE.md
```

### 3. Run with Production ASGI Server

```bash
# Using Gunicorn with Uvicorn workers (recommended)
pip install gunicorn

gunicorn main:app \
  --workers 4 \
  --worker-class uvicorn.workers.UvicornWorker \
  --bind 0.0.0.0:8000 \
  --access-logfile - \
  --error-logfile -
```

### 4. Setup Reverse Proxy (Nginx)

```nginx
upstream finance_api {
    server localhost:8000;
}

server {
    listen 80;
    server_name api.yourdomain.com;

    location / {
        proxy_pass http://finance_api;
        proxy_set_header Host $host;
        proxy_set_header X-Real-IP $remote_addr;
        proxy_set_header X-Forwarded-For $proxy_add_x_forwarded_for;
        proxy_set_header X-Forwarded-Proto $scheme;
    }
}
```

### 5. Enable HTTPS

Use Let's Encrypt with Certbot:

```bash
sudo certbot --nginx -d api.yourdomain.com
```

### 6. Setup Logging

Configure centralized logging for production (e.g., ELK Stack, Datadog). The application logs to stdout by default.

## Database Migration: SQLite → PostgreSQL

See [DATA_PERSISTENCE.md](DATA_PERSISTENCE.md) for detailed migration instructions:

```bash
# 1. Backup SQLite database
python db_utils.py backup

# 2. Update DATABASE_URL in .env to PostgreSQL
# 3. Run application - SQLAlchemy creates tables automatically
# 4. Migrate data using provided migration scripts
```

## Validation & Error Handling

The system implements multi-layer validation and semantic error handling:

**See [VALIDATION_AND_ERROR_HANDLING.md](VALIDATION_AND_ERROR_HANDLING.md) for:**
- Password strength requirements
- Username format rules
- Amount and date range validation
- Custom exception types and HTTP mappings
- Global exception handlers
- Error response formats

Example error response:

```json
{
  "status": "error",
  "error_type": "ValidationError",
  "message": "Invalid input",
  "details": [
    {"field": "password", "message": "Password must contain uppercase letter"}
  ]
}
```

## Architecture Overview

### Request Flow

```
HTTP Request
    ↓
Authentication (JWT verification)
    ↓
Authorization (Role & Permission check)
    ↓
Route Handler (Pydantic validation)
    ↓
Service Layer (Business logic & validation)
    ↓
ORM Layer (SQLAlchemy queries)
    ↓
Database (SQLite/PostgreSQL)
    ↓
Response (with error handling)
```

### Error Handling

- **400 Bad Request**: Validation errors
- **401 Unauthorized**: Missing/invalid authentication
- **403 Forbidden**: Insufficient permissions
- **404 Not Found**: Resource not found
- **409 Conflict**: Business logic violation
- **500 Internal Server Error**: Unexpected errors (with error ID for logging)

## Troubleshooting

### Common Issues

**Issue**: `ModuleNotFoundError: No module named 'fastapi'`
```bash
# Solution: Install dependencies
pip install -r requirements.txt
```

**Issue**: `SQLAlchemy operational error: database is locked`
```bash
# Solution: Close all connections, restart application
# This is a SQLite limitation - use PostgreSQL for concurrent access
```

**Issue**: `401 Unauthorized on protected endpoints`
```bash
# Solution: Ensure you're sending valid JWT token
# 1. Login to get token: POST /api/v1/auth/login
# 2. Include in header: Authorization: Bearer <token>
```

**Issue**: `403 Forbidden despite being logged in`
```bash
# Solution: Check user permissions
# 1. Verify user has required role
# 2. Verify role has required permission
# 3. Use: python db_utils.py users
```

**Issue**: `PORT 8000 already in use`
```bash
# Solution: Use different port
python -m uvicorn main:app --port 8001
```

## Documentation

| Document | Purpose |
|----------|---------|
| [VALIDATION_AND_ERROR_HANDLING.md](VALIDATION_AND_ERROR_HANDLING.md) | Validation rules, error types, exception handling patterns |
| [DATA_PERSISTENCE.md](DATA_PERSISTENCE.md) | Database architecture, schema, migration guide, backup/restore |
| [DASHBOARD_API_REFERENCE.md](DASHBOARD_API_REFERENCE.md) | Complete API endpoint documentation with examples |
| [DASHBOARD_IMPLEMENTATION_SUMMARY.md](DASHBOARD_IMPLEMENTATION_SUMMARY.md) | Analytics implementation details |

## Key Concepts

### User and Role Management

**Roles** represent access levels:
- **Viewer**: Dashboard read-only access
- **Analyst**: Record viewing and analytics
- **Admin**: Full CRUD and user management

**Many-to-Many Relationship**: A user can have multiple roles; a role can be assigned to multiple users.

### Authentication Flow

1. User logs in with username/password
2. Backend verifies credentials against bcrypt hash
3. JWT access token created (15 min default, configurable)
4. Client includes token in Authorization header
5. Backend validates token and enforces role-based permissions

### Audit Trail

All financial record modifications are logged with:
- User who made the change
- Timestamp of change
- Type of operation (CREATE/UPDATE/DELETE)
- Previous and new values (for updates)
- Body: { "username": "string", "password": "string" }
- Returns: { "access_token": "string", "token_type": "bearer", "user": {...} }
```

### User Management

```
POST /api/v1/users
- Create a new user
- Body: { "username": "string", "email": "string", "password": "string" }
- Returns: User object

GET /api/v1/users
- List all users (with pagination)
- Query: skip, limit
- Returns: List of user objects

GET /api/v1/users/{user_id}
- Get user by ID
- Returns: User object

PUT /api/v1/users/{user_id}
- Update user information
- Body: { "username": "string", "email": "string", "is_active": boolean }
- Returns: Updated user object

DELETE /api/v1/users/{user_id}
- Delete a user
- Returns: 204 No Content

POST /api/v1/users/{user_id}/roles
- Assign a role to a user
- Body: { "role_id": integer }
- Returns: Updated user object with roles

DELETE /api/v1/users/{user_id}/roles/{role_id}
- Remove a role from a user
- Returns: Updated user object
```

### Role Management

```
POST /api/v1/roles
- Create a new role
- Body: { "name": "string", "description": "string" }
- Returns: Role object

GET /api/v1/roles
- List all roles (with pagination)
- Query: skip, limit
- Returns: List of role objects

GET /api/v1/roles/{role_id}
- Get role by ID
- Returns: Role object

PUT /api/v1/roles/{role_id}
- Update role information
- Body: { "name": "string", "description": "string" }
- Returns: Updated role object

DELETE /api/v1/roles/{role_id}
- Delete a role
- Returns: 204 No Content
```

## Usage Examples

### 1. Create Roles

```bash
curl -X POST "http://localhost:8000/api/v1/roles" \
  -H "Content-Type: application/json" \
  -d '{
    "name": "Viewer",
    "description": "Can only view dashboard data"
  }'

curl -X POST "http://localhost:8000/api/v1/roles" \
  -H "Content-Type: application/json" \
  -d '{
    "name": "Analyst",
    "description": "Can view records and access insights"
  }'

curl -X POST "http://localhost:8000/api/v1/roles" \
  -H "Content-Type: application/json" \
  -d '{
    "name": "Admin",
    "description": "Can create, update, and manage records and users"
  }'
```

### 2. Create Users

```bash
curl -X POST "http://localhost:8000/api/v1/users" \
  -H "Content-Type: application/json" \
  -d '{
    "username": "john_doe",
    "email": "john@example.com",
    "password": "securepassword123"
  }'

curl -X POST "http://localhost:8000/api/v1/users" \
  -H "Content-Type: application/json" \
  -d '{
    "username": "jane_smith",
    "email": "jane@example.com",
    "password": "securepassword456"
  }'
```

### 3. Assign Roles to Users

```bash
# Assign Viewer role (ID: 1) to user (ID: 1)
curl -X POST "http://localhost:8000/api/v1/users/1/roles" \
  -H "Content-Type: application/json" \
  -d '{"role_id": 1}'

# Assign Admin role (ID: 3) to user (ID: 2)
curl -X POST "http://localhost:8000/api/v1/users/2/roles" \
  -H "Content-Type: application/json" \
  -d '{"role_id": 3}'
```

### 4. Authenticate User

```bash
curl -X POST "http://localhost:8000/api/v1/auth/login" \
  -H "Content-Type: application/json" \
  -d '{
    "username": "john_doe",
    "password": "securepassword123"
  }'
```

Response:
```json
{
  "access_token": "eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9...",
  "token_type": "bearer",
  "user": {
    "id": 1,
    "username": "john_doe",
    "email": "john@example.com",
    "is_active": true,
    "created_at": "2024-01-15T10:30:00",
    "updated_at": "2024-01-15T10:30:00",
    "roles": [
      {
        "id": 1,
        "name": "Viewer",
        "description": "Can only view dashboard data",
        "created_at": "2024-01-15T10:25:00",
        "updated_at": "2024-01-15T10:25:00"
      }
    ]
  }
}
```

### 5. Get User with Roles

```bash
curl -X GET "http://localhost:8000/api/v1/users/1" \
  -H "Content-Type: application/json"
```

## Error Handling

The API returns standard HTTP status codes:

- **200 OK**: Successful GET, PUT request
- **201 Created**: Successful POST request
- **204 No Content**: Successful DELETE request
- **400 Bad Request**: Invalid input or business logic error (e.g., duplicate user)
- **401 Unauthorized**: Invalid authentication credentials
- **404 Not Found**: Resource not found
- **500 Internal Server Error**: Server error

## Design Decisions

### 1. Layered Architecture
- **Models**: Database schema definition
- **Schemas**: Request/response validation using Pydantic
- **Services**: Business logic separated from HTTP handlers
- **Routers**: HTTP endpoint definitions

This separation ensures:
- Easy testing (can test services independently)
- Clear responsibility boundaries
- Maintainability and scalability

### 2. Many-to-Many User-Role Relationship
- A user can have multiple roles
- A role can be assigned to multiple users
- Managed through a join table (`user_role_association`)

### 3. Security
- Passwords hashed with bcrypt (not stored in plain text)
- JWT tokens for stateless authentication
- Support for token expiration
- User status management (active/inactive)

### 4. Database
- SQLite for local development (zero setup)
- SQLAlchemy ORM for database abstraction (easy to switch to PostgreSQL)
- Timestamps for created_at and updated_at tracking

## Financial Records Management

The backend now includes comprehensive financial records management functionality:

### Record Fields
Each financial record contains:
- **Amount**: Numeric value of the transaction
- **Type**: Either "income" or "expense"
- **Category**: Flexible categorization (e.g., Salary, Rent, Groceries)
- **Date**: When the transaction occurred
- **Notes**: Optional description

### Financial Records Endpoints

```
POST /api/v1/records?user_id={user_id}
- Create a new financial record
- Body: { "amount": float, "record_type": "income|expense", "category": string, "date": datetime, "notes": string }
- Returns: Financial record object

GET /api/v1/records?user_id={user_id}&skip=0&limit=50
- List all records for a user (paginated)
- Returns: List of records with summaries

GET /api/v1/records/{record_id}?user_id={user_id}
- Get a specific record
- Returns: Record object

PUT /api/v1/records/{record_id}?user_id={user_id}
- Update a record
- Body: { "amount": float, "record_type": string, "category": string, "date": datetime, "notes": string }
- Returns: Updated record object

DELETE /api/v1/records/{record_id}?user_id={user_id}
- Delete a record
- Returns: 204 No Content
```

### Filtering & Advanced Queries

```
GET /api/v1/records/filter/search?user_id={user_id}&record_type=income&category=Salary&min_amount=1000&max_amount=10000&skip=0&limit=50
- Advanced filtering with multiple criteria
- Available filters:
  - record_type: "income" or "expense"
  - category: Partial match search
  - start_date: Filter records after this date
  - end_date: Filter records before this date
  - min_amount: Minimum transaction amount
  - max_amount: Maximum transaction amount
- Returns: Filtered records with totals
```

### Analytics & Summary Endpoints

```
GET /api/v1/records/analytics/summary?user_id={user_id}&start_date=2024-01-01&end_date=2024-12-31
- Get financial summary for a user
- Optional date range filtering
- Returns:
  {
    "total_income": number,
    "total_expense": number,
    "net_amount": number,
    "total_records": number,
    "by_category": [ { "category": string, "count": int, "total_amount": float, "average_amount": float } ],
    "by_type": [ { "record_type": string, "count": int, "total_amount": float } ]
  }

GET /api/v1/records/analytics/categories?user_id={user_id}
- Get all unique categories for user
- Returns: List of category strings
```

### Example Usage

```bash
# Create a record
curl -X POST "http://localhost:8000/api/v1/records?user_id=1" \
  -H "Content-Type: application/json" \
  -d '{
    "amount": 5000,
    "record_type": "income",
    "category": "Salary",
    "date": "2024-03-01T10:00:00",
    "notes": "Monthly salary"
  }'

# Filter by type and amount
curl -X GET "http://localhost:8000/api/v1/records/filter/search?user_id=1&record_type=expense&min_amount=100&max_amount=500"

# Get summary
curl -X GET "http://localhost:8000/api/v1/records/analytics/summary?user_id=1"

# List categories
curl -X GET "http://localhost:8000/api/v1/records/analytics/categories?user_id=1"
```

## System Architecture - Part 2: Financial Records

### Models
- **FinancialRecord**: Stores transaction data with user reference

### Services
- **FinancialRecordService**: Business logic for CRUD, filtering, and analytics

### Schemas
- **FinancialRecordCreate/Update**: Request validation
- **FinancialRecordResponse**: Response formatting
- **FinancialSummary**: Analytics data

### Routers
- **financial_records**: API endpoints for records management and analytics

## Next Steps

This implementation provides a solid foundation for the finance dashboard backend. Future enhancements could include:

1. **Access Control**: Implement granular permissions per role (only users with "Admin" role can view others' records)
2. **Recurring Transactions**: Support for recurring/scheduled transactions
3. **Family Sharing**: Multi-user account support with shared budgets
4. **Budget Management**: Set and track budgets by category
5. **Audit Logging**: Track changes to records and user actions
6. **Rate Limiting**: Add rate limiting for API endpoints
7. **Caching**: Implement caching for frequently accessed data
8. **Unit Tests**: Add comprehensive test coverage
9. **Database Migrations**: Implement Alembic for schema versioning
10. **Production Deployment**: Configure for cloud deployment (Docker, Kubernetes, etc.)
11. **Data Export**: Export records to CSV/PDF
12. **Notifications**: Alert users for budget limits or unusual transactions

## Configuration

All settings can be customized in `.env` file or via environment variables:

- `DATABASE_URL`: Database connection string (default: SQLite local file)
- `SECRET_KEY`: JWT secret key (change in production!)
- `ALGORITHM`: JWT algorithm (default: HS256)
- `ACCESS_TOKEN_EXPIRE_MINUTES`: Token expiration time (default: 30 minutes)
- `API_V1_PREFIX`: API version prefix (default: /api/v1)

## Notes

- Default SECRET_KEY is for development only. Change it in production.
- The current implementation uses a mock authorization header. In production, implement proper JWT validation middleware.
- SQLite is suitable for development but should be replaced with PostgreSQL for production.
- CORS is currently open to all origins. Configure it properly for production.

## License

This project is provided as-is for educational and assessment purposes.
