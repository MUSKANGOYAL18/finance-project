from sqlalchemy.orm import Session
from typing import List, Optional
from datetime import datetime
from app.models.financial_record import FinancialRecord
from app.core.exceptions import (
    ValidationError,
    NegativeAmountError,
    InvalidDateRange,
    InvalidAmountRange,
    InvalidEnumValue,
    ResourceNotFound,
)
from app.core.validators import (
    validate_amount_value,
    validate_record_type,
    validate_date_range,
    validate_amount_range,
)


class FinancialRecordService:
    """Service for financial record operations"""

    @staticmethod
    def create_record(
        db: Session,
        user_id: int,
        amount: float,
        record_type: str,
        category: str,
        date: datetime,
        notes: Optional[str] = None
    ) -> FinancialRecord:
        """Create a new financial record with validation"""
        # Validate amount
        if amount <= 0:
            raise NegativeAmountError(amount)
        
        if not validate_amount_value(amount):
            raise ValidationError(
                f"Amount must be between 0.01 and 999999999.99. Got: {amount}",
                field="amount"
            )
        
        # Validate record type
        if not validate_record_type(record_type):
            raise InvalidEnumValue("record_type", record_type, ["income", "expense"])
        
        # Validate category
        if not category or len(category.strip()) == 0:
            raise ValidationError("Category cannot be empty", field="category")
        
        if len(category) > 100:
            raise ValidationError(
                f"Category must be 100 characters or less. Got: {len(category)}",
                field="category"
            )
        
        # Validate notes
        if notes and len(notes) > 500:
            raise ValidationError(
                f"Notes must be 500 characters or less. Got: {len(notes)}",
                field="notes"
            )
        
        # Validate date is not in future (optional: can be removed if needed)
        # if date > datetime.now():
        #     raise ValidationError("Date cannot be in the future", field="date")
        
        db_record = FinancialRecord(
            user_id=user_id,
            amount=amount,
            record_type=record_type.lower(),
            category=category.strip(),
            date=date,
            notes=notes.strip() if notes else None
        )
        
        try:
            db.add(db_record)
            db.commit()
            db.refresh(db_record)
            return db_record
        except Exception as e:
            db.rollback()
            raise ValidationError(f"Failed to create record: {str(e)}")

    @staticmethod
    def get_record_by_id(db: Session, record_id: int, user_id: int) -> Optional[FinancialRecord]:
        """Get record by ID (must belong to user)"""
        return db.query(FinancialRecord).filter(
            (FinancialRecord.id == record_id) & (FinancialRecord.user_id == user_id)
        ).first()

    @staticmethod
    def get_user_records(
        db: Session,
        user_id: int,
        skip: int = 0,
        limit: int = 50
    ) -> List[FinancialRecord]:
        """Get all records for a user with pagination"""
        return db.query(FinancialRecord).filter(
            FinancialRecord.user_id == user_id
        ).order_by(FinancialRecord.date.desc()).offset(skip).limit(limit).all()

    @staticmethod
    def get_user_records_count(db: Session, user_id: int) -> int:
        """Get total count of records for a user"""
        return db.query(FinancialRecord).filter(
            FinancialRecord.user_id == user_id
        ).count()

    @staticmethod
    def filter_records(
        db: Session,
        user_id: int,
        record_type: Optional[str] = None,
        category: Optional[str] = None,
        start_date: Optional[datetime] = None,
        end_date: Optional[datetime] = None,
        min_amount: Optional[float] = None,
        max_amount: Optional[float] = None,
        skip: int = 0,
        limit: int = 50
    ) -> List[FinancialRecord]:
        """Filter records based on criteria with validation"""
        # Validate date range
        if not validate_date_range(start_date, end_date):
            raise InvalidDateRange(start_date, end_date)
        
        # Validate amount range
        if not validate_amount_range(min_amount, max_amount):
            raise InvalidAmountRange(min_amount, max_amount)
        
        # Validate amounts are not negative
        if min_amount is not None and min_amount < 0:
            raise ValidationError("Min amount cannot be negative", field="min_amount")
        
        if max_amount is not None and max_amount < 0:
            raise ValidationError("Max amount cannot be negative", field="max_amount")
        
        # Validate record type if provided
        if record_type and not validate_record_type(record_type):
            raise InvalidEnumValue("record_type", record_type, ["income", "expense"])
        
        query = db.query(FinancialRecord).filter(FinancialRecord.user_id == user_id)
        
        if record_type:
            query = query.filter(FinancialRecord.record_type == record_type.lower())
        
        if category:
            query = query.filter(FinancialRecord.category.ilike(f"%{category}%"))
        
        if start_date:
            query = query.filter(FinancialRecord.date >= start_date)
        
        if end_date:
            query = query.filter(FinancialRecord.date <= end_date)
        
        if min_amount is not None:
            query = query.filter(FinancialRecord.amount >= min_amount)
        
        if max_amount is not None:
            query = query.filter(FinancialRecord.amount <= max_amount)
        
        return query.order_by(FinancialRecord.date.desc()).offset(skip).limit(limit).all()

    @staticmethod
    def filter_records_count(
        db: Session,
        user_id: int,
        record_type: Optional[str] = None,
        category: Optional[str] = None,
        start_date: Optional[datetime] = None,
        end_date: Optional[datetime] = None,
        min_amount: Optional[float] = None,
        max_amount: Optional[float] = None
    ) -> int:
        """Get count of filtered records"""
        query = db.query(FinancialRecord).filter(FinancialRecord.user_id == user_id)
        
        if record_type:
            query = query.filter(FinancialRecord.record_type == record_type)
        
        if category:
            query = query.filter(FinancialRecord.category.ilike(f"%{category}%"))
        
        if start_date:
            query = query.filter(FinancialRecord.date >= start_date)
        
        if end_date:
            query = query.filter(FinancialRecord.date <= end_date)
        
        if min_amount is not None:
            query = query.filter(FinancialRecord.amount >= min_amount)
        
        if max_amount is not None:
            query = query.filter(FinancialRecord.amount <= max_amount)
        
        return query.count()

    @staticmethod
    @staticmethod
    def update_record(
        db: Session,
        record_id: int,
        user_id: int,
        amount: Optional[float] = None,
        record_type: Optional[str] = None,
        category: Optional[str] = None,
        date: Optional[datetime] = None,
        notes: Optional[str] = None
    ) -> FinancialRecord:
        """Update a financial record with validation"""
        db_record = db.query(FinancialRecord).filter(
            (FinancialRecord.id == record_id) & (FinancialRecord.user_id == user_id)
        ).first()
        
        if not db_record:
            raise ResourceNotFound("Financial record", record_id)
        
        # Validate and update amount
        if amount is not None:
            if amount <= 0:
                raise NegativeAmountError(amount)
            if not validate_amount_value(amount):
                raise ValidationError(
                    f"Amount must be between 0.01 and 999999999.99. Got: {amount}",
                    field="amount"
                )
            db_record.amount = amount
        
        # Validate and update record type
        if record_type is not None:
            if not validate_record_type(record_type):
                raise InvalidEnumValue("record_type", record_type, ["income", "expense"])
            db_record.record_type = record_type.lower()
        
        # Validate and update category
        if category is not None:
            if not category or len(category.strip()) == 0:
                raise ValidationError("Category cannot be empty", field="category")
            if len(category) > 100:
                raise ValidationError(
                    f"Category must be 100 characters or less. Got: {len(category)}",
                    field="category"
                )
            db_record.category = category.strip()
        
        # Validate and update date
        if date is not None:
            db_record.date = date
        
        # Validate and update notes
        if notes is not None:
            if notes and len(notes) > 500:
                raise ValidationError(
                    f"Notes must be 500 characters or less. Got: {len(notes)}",
                    field="notes"
                )
            db_record.notes = notes.strip() if notes else None
        
        try:
            db.commit()
            db.refresh(db_record)
            return db_record
        except Exception as e:
            db.rollback()
            raise ValidationError(f"Failed to update record: {str(e)}")

    @staticmethod
    def delete_record(db: Session, record_id: int, user_id: int) -> bool:
        """Delete a financial record"""
        db_record = db.query(FinancialRecord).filter(
            (FinancialRecord.id == record_id) & (FinancialRecord.user_id == user_id)
        ).first()
        
        if not db_record:
            return False
        
        db.delete(db_record)
        db.commit()
        
        return True

    @staticmethod
    def get_user_summary(
        db: Session,
        user_id: int,
        start_date: Optional[datetime] = None,
        end_date: Optional[datetime] = None
    ) -> dict:
        """Get financial summary for a user"""
        query = db.query(FinancialRecord).filter(FinancialRecord.user_id == user_id)
        
        if start_date:
            query = query.filter(FinancialRecord.date >= start_date)
        
        if end_date:
            query = query.filter(FinancialRecord.date <= end_date)
        
        records = query.all()
        
        total_income = sum(r.amount for r in records if r.record_type == "income")
        total_expense = sum(r.amount for r in records if r.record_type == "expense")
        
        # Summary by category
        category_summary = {}
        for record in records:
            if record.category not in category_summary:
                category_summary[record.category] = {"count": 0, "total": 0, "amounts": []}
            category_summary[record.category]["count"] += 1
            category_summary[record.category]["total"] += record.amount
            category_summary[record.category]["amounts"].append(record.amount)
        
        by_category = []
        for category, data in category_summary.items():
            by_category.append({
                "category": category,
                "count": data["count"],
                "total_amount": data["total"],
                "average_amount": data["total"] / data["count"] if data["count"] > 0 else 0
            })
        
        # Summary by type
        by_type = []
        type_summary = {}
        for record in records:
            if record.record_type not in type_summary:
                type_summary[record.record_type] = {"count": 0, "total": 0}
            type_summary[record.record_type]["count"] += 1
            type_summary[record.record_type]["total"] += record.amount
        
        for rtype, data in type_summary.items():
            by_type.append({
                "record_type": rtype,
                "count": data["count"],
                "total_amount": data["total"]
            })
        
        return {
            "total_income": total_income,
            "total_expense": total_expense,
            "net_amount": total_income - total_expense,
            "total_records": len(records),
            "by_category": by_category,
            "by_type": by_type
        }

    @staticmethod
    def get_categories(db: Session, user_id: int) -> List[str]:
        """Get all unique categories for a user"""
        results = db.query(FinancialRecord.category).filter(
            FinancialRecord.user_id == user_id
        ).distinct().all()
        
        return [r[0] for r in results]
