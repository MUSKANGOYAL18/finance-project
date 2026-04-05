## Data Persistence Architecture

This document details the data persistence approach used in the Finance Data Processing application.

---

## 1. Overview

The application uses a **multi-tier database architecture** designed for both development and production:

| Component | Development | Production |
|-----------|-------------|-----------|
| **Database** | SQLite | PostgreSQL / MySQL |
| **ORM** | SQLAlchemy 2.0.23 | SQLAlchemy 2.0.23 (same) |
| **File** | `finance_data.db` | Managed by database server |
| **Setup** | Zero external dependencies | Requires database server |

**Why this approach?**
- Local development requires no setup (SQLite file-based)
- Production code is identical (same ORM, models)
- Easy migration path: change `DATABASE_URL`, run app
- Proper schema with relationships and constraints
- ACID compliance on both SQLite and production databases

---

## 2. Database Technology Details

### SQLite (Development)
- **Connection String**: `sqlite:///./finance_data.db`
- **File Location**: Root directory of project
- **Pros**: 
  - No external dependencies
  - Instant setup
  - Perfect for testing
  - Easy to backup (copy the file)
  - ACID compliant
- **Cons**:
  - Limited concurrent write capability
  - Single-user focus
  - Not suitable for high-traffic production

### PostgreSQL (Production-Ready)
- **Connection String Pattern**: `postgresql://user:password@host:port/dbname`
- **Configured via**: `DATABASE_URL` environment variable
- **Pros**:
  - Multi-user concurrent access
  - Enterprise-grade reliability
  - Advanced features (JSON, arrays, etc.)
  - Built-in replication and backups
- **Cons**:
  - Requires external database server
  - More complex deployment

---

## 3. SQLAlchemy ORM Configuration

### Location: `app/database.py`

```python
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker, declarative_base

DATABASE_URL = os.getenv("DATABASE_URL", "sqlite:///./finance_data.db")

engine = create_engine(
    DATABASE_URL,
    connect_args={"check_same_thread": False}  # SQLite-specific: allow threading
)

SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)
Base = declarative_base()

def get_db():
    """Dependency injection for database sessions"""
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()
```

**Key Components:**

1. **Engine**: Connection pool and execution context
2. **SessionLocal**: Session factory bound to engine
3. **Base**: Declarative base for all models
4. **get_db()**: FastAPI dependency for session injection

### Session Management in Routes

```python
from sqlalchemy.orm import Session
from app.database import get_db

@router.get("/records")
def list_records(
    db: Session = Depends(get_db),
    user: User = Depends(get_current_user)
):
    """Database session automatically provided and cleaned up"""
    records = db.query(FinancialRecord).filter(
        FinancialRecord.user_id == user.id
    ).all()
    return records
    # Session automatically rolled back on exception
    # Session automatically closed after response
```

---

## 4. Database Models

### User & Role Management

**Location:** `app/models/user.py`

```
users (table)
├── id: INTEGER PRIMARY KEY
├── username: VARCHAR(32) UNIQUE NOT NULL
├── email: VARCHAR(255) UNIQUE NOT NULL
├── password_hash: VARCHAR(255) NOT NULL
├── is_active: BOOLEAN DEFAULT TRUE
├── created_at: TIMESTAMP
├── updated_at: TIMESTAMP
└── roles: [Many-to-Many via user_role_association]

roles (table)
├── id: INTEGER PRIMARY KEY
├── name: VARCHAR(100) UNIQUE NOT NULL
├── description: TEXT
├── created_at: TIMESTAMP
└── updated_at: TIMESTAMP

user_role_association (association table)
├── user_id: INTEGER FOREIGN KEY → users.id
├── role_id: INTEGER FOREIGN KEY → roles.id
└── PRIMARY KEY (user_id, role_id)
```

**Key Features:**
- Unique constraints on username and email
- Password stored as bcrypt hash (never plain text)
- Soft activation flag (is_active) for user management
- Timestamps for audit trails
- Many-to-many relationship for flexible role assignment

### Financial Records

**Location:** `app/models/financial_record.py`

```
financial_records (table)
├── id: INTEGER PRIMARY KEY
├── user_id: INTEGER FOREIGN KEY → users.id
├── amount: DECIMAL(12,2) NOT NULL
├── record_type: VARCHAR(20) NOT NULL
│   └── Values: "income", "expense"
├── category: VARCHAR(100) NOT NULL
├── date: DATETIME NOT NULL
├── notes: TEXT (Optional)
├── created_at: TIMESTAMP
├── updated_at: TIMESTAMP
├── INDEX (user_id) - Fast filtering by user
├── INDEX (user_id, date) - Fast date range queries
└── INDEX (category) - Fast category filtering
```

**Key Features:**
- Foreign key to users for data ownership
- Type safety with DECIMAL for financial amounts
- Enum-like record_type field
- Indexes on frequently queried columns
- Timestamps for audit trails and sorting

### Relationships

```
User (1) ──→ (many) FinancialRecord
        ├─ Create records
        ├─ Read records
        ├─ Update records
        └─ Delete records (cascade)

User (many) ←→ (many) Role
        └─ Via association table
```

---

## 5. Database Initialization

### Automatic on App Startup

**Location:** `main.py`

```python
from app.database import engine, Base
from app.models.user import User, Role
from app.models.financial_record import FinancialRecord

# Create all tables on startup
Base.metadata.create_all(bind=engine)
```

**Process:**
1. App starts
2. SQLAlchemy reflects current schema
3. Creates only tables that don't exist
4. Leaves existing tables unchanged
5. App is ready to serve requests

**Initial State:**
- Empty users table
- Empty roles table
- Empty financial_records table
- Ready for registering users and entering data

### Manual Table Creation (if needed)

```python
from app.database import engine, Base
from app.models import user, financial_record

# Create specific tables
Base.metadata.create_all(bind=engine, tables=[
    user.User.__table__,
    financial_record.FinancialRecord.__table__
])
```

---

## 6. Environment Configuration

### Location: `app/core/config.py`

```python
from pydantic_settings import BaseSettings

class Settings(BaseSettings):
    DATABASE_URL: str = "sqlite:///./finance_data.db"
    SECRET_KEY: str = "your-secret-key-here"
    ALGORITHM: str = "HS256"
    ACCESS_TOKEN_EXPIRE_MINUTES: int = 30
    
    class Config:
        env_file = ".env"
        env_file_encoding = "utf-8"
```

### Environment Variables: `.env`

```bash
# Database Configuration
DATABASE_URL=sqlite:///./finance_data.db

# For PostgreSQL production:
# DATABASE_URL=postgresql://user:password@localhost:5432/finance_db

# Security
SECRET_KEY=your-very-secret-key-change-in-production
ALGORITHM=HS256
ACCESS_TOKEN_EXPIRE_MINUTES=30

# API
API_V1_PREFIX=/api/v1
```

---

## 7. Data Persistence Guarantees

### ACID Compliance

| Property | SQLite | PostgreSQL |
|----------|--------|-----------|
| **Atomicity** | ✅ Yes | ✅ Yes |
| **Consistency** | ✅ Yes | ✅ Yes |
| **Isolation** | ⚠️ Limited | ✅ Full |
| **Durability** | ✅ Yes | ✅ Yes |

**What this means:**
- **Atomicity**: Transactions succeed or fail completely
- **Consistency**: Database never in invalid state
- **Isolation**: Concurrent operations don't interfere (limited on SQLite)
- **Durability**: Committed data survives power loss

### Transaction Example

```python
from sqlalchemy.exc import SQLAlchemyError

def create_record_safe(db: Session, user_id: int, amount: float, category: str):
    try:
        record = FinancialRecord(
            user_id=user_id,
            amount=amount,
            category=category,
            record_type="expense"
        )
        db.add(record)
        db.commit()  # All-or-nothing: succeeds or rolls back
        db.refresh(record)
        return record
    except SQLAlchemyError as e:
        db.rollback()  # Undo on error
        raise ValidationError(f"Failed to save: {str(e)}")
```

---

## 8. Backup and Restore

### Backup SQLite Database

**Manual Backup:**
```bash
# Copy database file to safe location
cp finance_data.db backup_finance_data_2026-04-02.db

# Or with timestamp
cp finance_data.db "backups/finance_data_$(date +%Y%m%d_%H%M%S).db"
```

**Automated Daily Backup (cron):**
```bash
# In crontab (runs daily at 2 AM)
0 2 * * * cp /path/to/finance_data.db /path/to/backups/backup_$(date +\%Y\%m\%d).db

# Keep only last 30 days
0 3 * * * find /path/to/backups -name "backup_*.db" -mtime +30 -delete
```

**Python Backup Script:**
```python
import shutil
from datetime import datetime

def backup_database():
    timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    backup_file = f"backups/finance_data_backup_{timestamp}.db"
    shutil.copy("finance_data.db", backup_file)
    print(f"Backed up to {backup_file}")
```

### Restore SQLite Database

```bash
# Restore from backup
cp backup_finance_data_2026-04-02.db finance_data.db

# Restart app
python main.py
```

### Backup PostgreSQL Database

```bash
# Full backup
pg_dump -U username -h localhost database_name > backup.sql

# Compressed backup
pg_dump -U username -h localhost database_name | gzip > backup.sql.gz

# Restore from backup
psql -U username -h localhost database_name < backup.sql
gunzip < backup.sql.gz | psql -U username -h localhost database_name
```

---

## 9. Migration to Production (PostgreSQL)

### Step 1: Setup PostgreSQL

```bash
# Install PostgreSQL
# On macOS:
brew install postgresql

# On Ubuntu:
sudo apt-get install postgresql postgresql-contrib

# Start PostgreSQL service
brew services start postgresql  # macOS
sudo systemctl start postgresql  # Linux

# Create database and user
createdb finance_db
psql -U postgres
```

```sql
-- In PostgreSQL console
CREATE USER finance_user WITH PASSWORD 'secure_password_here';
CREATE DATABASE finance_db OWNER finance_user;
GRANT ALL PRIVILEGES ON DATABASE finance_db TO finance_user;
\q
```

### Step 2: Update Connection String

**In `.env`:**
```bash
# Replace SQLite
DATABASE_URL=postgresql://finance_user:secure_password_here@localhost:5432/finance_db
```

### Step 3: Update Requirements

**Add PostgreSQL driver:**
```bash
pip install psycopg2-binary
# or
pip install psycopg[binary]
```

### Step 4: Run App

```bash
python main.py
```

The same code will:
1. Connect to PostgreSQL instead of SQLite
2. Create tables using the exact same models
3. Demonstrate data persistence with production database

---

## 10. Database Scaling Strategies

### For Small Deployments (1-10 users)
✅ **Use**: SQLite or single PostgreSQL instance
- No replication needed
- Daily backups sufficient
- 1 application server

### For Medium Deployments (10-100 users)
✅ **Use**: PostgreSQL with connection pooling
- Read replicas for reporting
- Automated backups with retention
- 2-4 application servers

### For Large Deployments (100+ users)
✅ **Use**: PostgreSQL with primary-replica setup
- Multi-replica read scaling
- Point-in-time recovery
- Monitoring and alerting
- 4+ application servers + load balancer

---

## 11. Current Database State

### SQLite Database File

```
finance_data.db
├─ Size: Grows with data entries
├─ Location: Project root
├─ Format: SQLite 3 binary
└─ Includes:
   ├─ schema (tables, indexes, constraints)
   ├─ data (all users, roles, records)
   └─ transaction log (for ACID)
```

### Inspecting SQLite Database

```bash
# View all tables
sqlite3 finance_data.db ".tables"

# View schema
sqlite3 finance_data.db ".schema users"
sqlite3 finance_data.db ".schema financial_records"

# Query data
sqlite3 finance_data.db "SELECT COUNT(*) FROM users;"
sqlite3 finance_data.db "SELECT * FROM financial_records LIMIT 10;"

# Database stats
sqlite3 finance_data.db "SELECT page_count * page_size as size FROM pragma_page_count(), pragma_page_size();"
```

---

## 12. Performance Characteristics

### SQLite (Development/Small Scale)
| Metric | Performance |
|--------|-------------|
| **Concurrent Readers** | Limited |
| **Concurrent Writers** | **1 only** (locked) |
| **Query Speed** | Fast for < 100K records |
| **Connection Setup** | Instant (file-based) |
| **Backup Time** | <1 second |

### PostgreSQL (Production)
| Metric | Performance |
|--------|-------------|
| **Concurrent Readers** | Unlimited |
| **Concurrent Writers** | Unlimited |
| **Query Speed** | Very fast with indexes |
| **Connection Setup** | Network dependent (typically 10-50ms) |
| **Backup Time** | Depends on size |

---

## 13. Data Validation & Integrity

### Database Constraints

```sql
-- Users table
UNIQUE (username)          -- No duplicate usernames
UNIQUE (email)             -- No duplicate emails
NOT NULL (username, email) -- Required fields

-- Financial Records
NOT NULL (user_id, amount, record_type, category, date)
CHECK (amount > 0)         -- Positive amounts only
CHECK (record_type IN ('income', 'expense'))

-- Foreign Keys
financial_records.user_id → users.id (cascade delete)
user_role_association → users.id (cascade delete)
user_role_association → roles.id (cascade delete)
```

### Application-Level Validation

See [VALIDATION_AND_ERROR_HANDLING.md](VALIDATION_AND_ERROR_HANDLING.md) for:
- Password strength validation
- Amount range validation
- Date range validation
- Category format validation

---

## 14. Troubleshooting

### Common Issues

**Issue**: "database is locked"
```
Cause: Multiple processes writing to SQLite simultaneously
Solution:
1. Limit concurrent writers in SQLite
2. Migrate to PostgreSQL for production
3. Increase timeout: engine = create_engine(..., connect_args={"timeout": 30})
```

**Issue**: "tables not created"
```
Cause: Models not imported before Base.metadata.create_all()
Solution:
from app.models.user import User
from app.models.financial_record import FinancialRecord
Base.metadata.create_all(bind=engine)
```

**Issue**: "database file grows too large"
```
Cause: SQLite doesn't auto-shrink after deletes
Solution:
1. Run VACUUM: sqlite3 finance_data.db VACUUM
2. Or periodically: db.execute("VACUUM")
3. Better: Migrate to PostgreSQL
```

**Issue**: "connection lost"
```
Cause (PostgreSQL): Network timeout or database down
Solution:
1. Check database server is running
2. Verify connection string in .env
3. Check firewall/network rules
```

---

## 15. Summary

| Aspect | Implementation |
|--------|-----------------|
| **Type** | Relational (SQLite/PostgreSQL) |
| **Development** | SQLite file-based, zero dependencies |
| **Production** | PostgreSQL or other enterprise database |
| **ORM** | SQLAlchemy 2.0.23 (same code for both) |
| **Schema** | Automated on app startup |
| **ACID** | ✅ Fully supported |
| **Backups** | Manual or automated (copy file or pg_dump) |
| **Scalability** | Yes - code doesn't change, database scales |
| **Current Scale** | Suitable for development/testing |
| **Production Ready** | Yes - switch to `DATABASE_URL` PostgreSQL |

---

## Getting Started

### 1. Verify Database Setup
```bash
# Check finance_data.db exists
ls -lh finance_data.db

# Or create and explore
sqlite3 finance_data.db ".tables"
```

### 2. Start Application
```bash
python main.py
# Tables created automatically
# Ready to create users and records
```

### 3. Test Persistence
```bash
# Create a user via API
curl -X POST http://localhost:8000/api/v1/users \
  -H "Content-Type: application/json" \
  -d '{"username":"john","email":"john@example.com","password":"SecurePass123"}'

# Restart application
# User data persisted - verify with GET
```

### 4. Monitor Data Growth
```bash
# Check database size
du -h finance_data.db

# View record count
sqlite3 finance_data.db "SELECT COUNT(*) FROM financial_records;"
```
