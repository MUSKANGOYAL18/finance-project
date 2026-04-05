#!/usr/bin/env python
"""
Database utilities for Finance Data Processing application.
Provides commands to inspect, manage, and troubleshoot the database.
"""

import os
import sys
import sqlite3
from datetime import datetime
from pathlib import Path
from sqlalchemy import inspect, text
from app.database import engine, Base, SessionLocal
from app.core.config import settings
from app.models.user import User, Role
from app.models.financial_record import FinancialRecord


def get_db_type():
    """Determine if using SQLite or PostgreSQL"""
    db_url = settings.DATABASE_URL
    if "sqlite" in db_url:
        return "SQLite"
    elif "postgresql" in db_url:
        return "PostgreSQL"
    else:
        return "Unknown"


def info():
    """Display database information"""
    print("\n" + "=" * 60)
    print("DATABASE INFORMATION")
    print("=" * 60)
    
    db_type = get_db_type()
    print(f"\n📊 Database Type: {db_type}")
    print(f"🔗 Connection String: {settings.DATABASE_URL}")
    
    if db_type == "SQLite":
        db_file = settings.DATABASE_URL.replace("sqlite:///./", "")
        if os.path.exists(db_file):
            size_mb = os.path.getsize(db_file) / (1024 * 1024)
            print(f"📁 File Location: {os.path.abspath(db_file)}")
            print(f"📏 File Size: {size_mb:.2f} MB")
        else:
            print(f"❌ Database file not found: {db_file}")
            return
    
    # Get table info
    inspector = inspect(engine)
    tables = inspector.get_table_names()
    
    print(f"\n📋 Tables Created ({len(tables)}):")
    for table in tables:
        print(f"   • {table}")
    
    # Get record counts
    print(f"\n📊 Data Statistics:")
    db = SessionLocal()
    try:
        user_count = db.query(User).count()
        role_count = db.query(Role).count()
        record_count = db.query(FinancialRecord).count()
        
        print(f"   • Users: {user_count}")
        print(f"   • Roles: {role_count}")
        print(f"   • Financial Records: {record_count}")
        
        if user_count > 0:
            latest_user = db.query(User).order_by(User.created_at.desc()).first()
            print(f"   • Latest User: {latest_user.username} ({latest_user.created_at})")
        
        if record_count > 0:
            total_income = db.query(FinancialRecord).filter(
                FinancialRecord.record_type == "income"
            ).count()
            total_expense = db.query(FinancialRecord).filter(
                FinancialRecord.record_type == "expense"
            ).count()
            print(f"   • Income Records: {total_income}")
            print(f"   • Expense Records: {total_expense}")
    finally:
        db.close()
    
    print("\n" + "=" * 60 + "\n")


def schema():
    """Display database schema"""
    print("\n" + "=" * 60)
    print("DATABASE SCHEMA")
    print("=" * 60)
    
    inspector = inspect(engine)
    
    for table_name in sorted(inspector.get_table_names()):
        print(f"\n📋 Table: {table_name.upper()}")
        print("-" * 60)
        
        # Columns
        columns = inspector.get_columns(table_name)
        print("Columns:")
        for col in columns:
            nullable = "nullable" if col['nullable'] else "NOT NULL"
            print(f"  • {col['name']:<20} {str(col['type']):<20} {nullable}")
        
        # Primary Keys
        pk = inspector.get_pk_constraint(table_name)
        if pk and pk['constrained_columns']:
            print(f"Primary Key: {', '.join(pk['constrained_columns'])}")
        
        # Foreign Keys
        fks = inspector.get_foreign_keys(table_name)
        if fks:
            print("Foreign Keys:")
            for fk in fks:
                print(f"  • {fk['constrained_columns'][0]} → {fk['referred_table']}.{fk['referred_columns'][0]}")
        
        # Indexes
        indexes = inspector.get_indexes(table_name)
        if indexes:
            print("Indexes:")
            for idx in indexes:
                cols = ', '.join(idx['column_names'])
                print(f"  • {idx['name']} ({cols})")
    
    print("\n" + "=" * 60 + "\n")


def users():
    """List all users"""
    print("\n" + "=" * 60)
    print("USERS")
    print("=" * 60)
    
    db = SessionLocal()
    try:
        users_list = db.query(User).all()
        
        if not users_list:
            print("\n❌ No users found\n")
            return
        
        print(f"\n📊 Total Users: {len(users_list)}\n")
        print(f"{'ID':<5} {'Username':<20} {'Email':<30} {'Active':<8} {'Created':<20}")
        print("-" * 80)
        
        for user in users_list:
            active = "✅ Yes" if user.is_active else "❌ No"
            print(f"{user.id:<5} {user.username:<20} {user.email:<30} {active:<8} {user.created_at.strftime('%Y-%m-%d %H:%M:%S'):<20}")
            
            # Show roles
            if user.roles:
                roles_str = ", ".join([r.name for r in user.roles])
                print(f"      ↳ Roles: {roles_str}")
        
    finally:
        db.close()
    
    print("\n" + "=" * 60 + "\n")


def records(limit=10, record_type=None):
    """List financial records"""
    print("\n" + "=" * 60)
    print(f"FINANCIAL RECORDS (Limit: {limit})")
    print("=" * 60)
    
    db = SessionLocal()
    try:
        query = db.query(FinancialRecord)
        
        if record_type:
            query = query.filter(FinancialRecord.record_type == record_type)
        
        records_list = query.order_by(FinancialRecord.date.desc()).limit(limit).all()
        
        if not records_list:
            filter_text = f" with type '{record_type}'" if record_type else ""
            print(f"\n❌ No records found{filter_text}\n")
            return
        
        print(f"\n📊 Total Records: {db.query(FinancialRecord).count()}\n")
        
        if record_type:
            print(f"Filtered by type: {record_type}\n")
        
        print(f"{'ID':<5} {'User':<15} {'Type':<10} {'Amount':<12} {'Category':<20} {'Date':<20}")
        print("-" * 85)
        
        for record in records_list:
            user = db.query(User).filter(User.id == record.user_id).first()
            username = user.username if user else "Unknown"
            print(f"{record.id:<5} {username:<15} {record.record_type:<10} {record.amount:<12.2f} {record.category:<20} {record.date.strftime('%Y-%m-%d %H:%M:%S'):<20}")
            if record.notes:
                print(f"     ↳ Notes: {record.notes}")
        
    finally:
        db.close()
    
    print("\n" + "=" * 60 + "\n")


def create_tables():
    """Create all database tables"""
    print("\n" + "=" * 60)
    print("CREATING TABLES")
    print("=" * 60)
    
    try:
        print("\n⏳ Creating tables...")
        Base.metadata.create_all(bind=engine)
        print("✅ Tables created successfully!\n")
        info()
    except Exception as e:
        print(f"\n❌ Error creating tables: {str(e)}\n")
        sys.exit(1)


def drop_tables():
    """Drop all database tables"""
    print("\n" + "=" * 60)
    print("⚠️  DROP ALL TABLES")
    print("=" * 60)
    
    response = input("\n⚠️  This will DELETE all data. Are you sure? (yes/no): ")
    
    if response.lower() != "yes":
        print("❌ Cancelled\n")
        return
    
    try:
        print("\n⏳ Dropping tables...")
        Base.metadata.drop_all(bind=engine)
        print("✅ All tables dropped successfully!\n")
    except Exception as e:
        print(f"\n❌ Error dropping tables: {str(e)}\n")
        sys.exit(1)


def reset():
    """Reset database (drop and recreate)"""
    print("\n" + "=" * 60)
    print("⚠️  RESET DATABASE")
    print("=" * 60)
    
    response = input("\n⚠️  This will DELETE all data and recreate tables. Are you sure? (yes/no): ")
    
    if response.lower() != "yes":
        print("❌ Cancelled\n")
        return
    
    try:
        print("\n⏳ Resetting database...")
        Base.metadata.drop_all(bind=engine)
        print("✅ Tables dropped")
        
        Base.metadata.create_all(bind=engine)
        print("✅ Tables recreated")
        print("\n✅ Database reset successfully!\n")
        info()
    except Exception as e:
        print(f"\n❌ Error: {str(e)}\n")
        sys.exit(1)


def backup():
    """Backup SQLite database"""
    db_type = get_db_type()
    
    if db_type != "SQLite":
        print(f"\n❌ Backup only supported for SQLite (current: {db_type})\n")
        return
    
    print("\n" + "=" * 60)
    print("BACKUP DATABASE")
    print("=" * 60)
    
    db_file = "finance_data.db"
    
    if not os.path.exists(db_file):
        print(f"\n❌ Database file not found: {db_file}\n")
        return
    
    try:
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        backup_dir = "backups"
        os.makedirs(backup_dir, exist_ok=True)
        
        backup_file = f"{backup_dir}/finance_data_backup_{timestamp}.db"
        
        import shutil
        shutil.copy(db_file, backup_file)
        
        size_mb = os.path.getsize(backup_file) / (1024 * 1024)
        print(f"\n✅ Backup created: {backup_file}")
        print(f"📏 Size: {size_mb:.2f} MB\n")
    except Exception as e:
        print(f"\n❌ Backup failed: {str(e)}\n")
        sys.exit(1)


def clean():
    """Clean up empty backups or old files"""
    print("\n" + "=" * 60)
    print("CLEANUP")
    print("=" * 60)
    
    if os.path.exists("backups"):
        backups = list(Path("backups").glob("*.db"))
        print(f"\n📋 Found {len(backups)} backup files:")
        for backup in sorted(backups):
            size_mb = backup.stat().st_size / (1024 * 1024)
            print(f"   • {backup.name} ({size_mb:.2f} MB)")
    
    print("\n✅ Cleanup check complete\n")


def help_command():
    """Show help messages"""
    help_text = """
    Database Utilities for Finance Data Processing

    Usage: python db_utils.py <command> [options]

    Commands:
        info              Show database information and statistics
        schema            Display complete database schema
        users             List all users in database
        records [type]    List financial records (optionally filter by income/expense)
        create            Create all database tables
        drop              Drop all database tables (destructive!)
        reset             Reset database - drop and recreate (destructive!)
        backup            Create backup of SQLite database
        clean             Show cleanup information
        help              Show this help message

    Examples:
        python db_utils.py info
        python db_utils.py records
        python db_utils.py records expense
        python db_utils.py schema
        python db_utils.py users
        python db_utils.py backup
        python db_utils.py reset

    For PostgreSQL connections, set DATABASE_URL in .env:
        DATABASE_URL=postgresql://user:password@localhost:5432/dbname
    """
    print(help_text)


def main():
    if len(sys.argv) < 2:
        help_command()
        return
    
    command = sys.argv[1].lower()
    
    commands = {
        "info": info,
        "schema": schema,
        "users": users,
        "records": lambda: records(limit=10, record_type=sys.argv[2] if len(sys.argv) > 2 else None),
        "create": create_tables,
        "drop": drop_tables,
        "reset": reset,
        "backup": backup,
        "clean": clean,
        "help": help_command,
    }
    
    if command in commands:
        commands[command]()
    else:
        print(f"❌ Unknown command: {command}\n")
        help_command()


if __name__ == "__main__":
    main()
