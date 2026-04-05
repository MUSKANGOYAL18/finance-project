from sqlalchemy.orm import Session
from sqlalchemy import func, extract
from typing import List, Optional, Dict, Tuple
from datetime import datetime, timedelta
from collections import defaultdict
import statistics
from app.models.financial_record import FinancialRecord


class DashboardService:
    """Service for dashboard and summary aggregations"""

    @staticmethod
    def get_dashboard_summary(
        db: Session,
        user_id: int,
        start_date: Optional[datetime] = None,
        end_date: Optional[datetime] = None
    ) -> Dict:
        """Get high-level dashboard summary"""
        query = db.query(FinancialRecord).filter(FinancialRecord.user_id == user_id)
        
        if start_date:
            query = query.filter(FinancialRecord.date >= start_date)
        
        if end_date:
            query = query.filter(FinancialRecord.date <= end_date)
        
        records = query.all()
        
        total_income = sum(r.amount for r in records if r.record_type == "income")
        total_expense = sum(r.amount for r in records if r.record_type == "expense")
        income_count = len([r for r in records if r.record_type == "income"])
        expense_count = len([r for r in records if r.record_type == "expense"])
        
        period_str = DashboardService._format_period(start_date, end_date)
        
        return {
            "total_income": total_income,
            "total_expense": total_expense,
            "net_balance": total_income - total_expense,
            "total_transactions": len(records),
            "income_count": income_count,
            "expense_count": expense_count,
            "time_period": period_str
        }

    @staticmethod
    def get_category_breakdown(
        db: Session,
        user_id: int,
        start_date: Optional[datetime] = None,
        end_date: Optional[datetime] = None,
        record_type: Optional[str] = None
    ) -> List[Dict]:
        """Get category-wise breakdown"""
        query = db.query(FinancialRecord).filter(FinancialRecord.user_id == user_id)
        
        if start_date:
            query = query.filter(FinancialRecord.date >= start_date)
        
        if end_date:
            query = query.filter(FinancialRecord.date <= end_date)
        
        if record_type:
            query = query.filter(FinancialRecord.record_type == record_type)
        
        records = query.all()
        
        # Group by category
        categories = defaultdict(lambda: {"income": 0, "expense": 0, "count": 0})
        
        for record in records:
            if record.record_type == "income":
                categories[record.category]["income"] += record.amount
            else:
                categories[record.category]["expense"] += record.amount
            categories[record.category]["count"] += 1
        
        # Calculate totals for percentage calculation
        total_income = sum(r.amount for r in records if r.record_type == "income")
        total_expense = sum(r.amount for r in records if r.record_type == "expense")
        
        result = []
        for category, data in categories.items():
            net = data["income"] - data["expense"]
            
            # Calculate percentage of total
            if data["income"] > 0:
                percentage = (data["income"] / total_income * 100) if total_income > 0 else 0
            else:
                percentage = (data["expense"] / total_expense * 100) if total_expense > 0 else 0
            
            result.append({
                "category": category,
                "income": data["income"],
                "expense": data["expense"],
                "net": net,
                "transaction_count": data["count"],
                "percentage_of_total": round(percentage, 2)
            })
        
        # Sort by expense amount descending
        result.sort(key=lambda x: x["expense"], reverse=True)
        
        return result

    @staticmethod
    def get_health_indicators(
        db: Session,
        user_id: int,
        start_date: Optional[datetime] = None,
        end_date: Optional[datetime] = None
    ) -> Dict:
        """Calculate financial health indicators"""
        query = db.query(FinancialRecord).filter(FinancialRecord.user_id == user_id)
        
        if start_date:
            query = query.filter(FinancialRecord.date >= start_date)
        
        if end_date:
            query = query.filter(FinancialRecord.date <= end_date)
        
        records = query.all()
        
        total_income = sum(r.amount for r in records if r.record_type == "income")
        total_expense = sum(r.amount for r in records if r.record_type == "expense")
        net = total_income - total_expense
        
        # Calculate ratios
        savings_rate = (net / total_income * 100) if total_income > 0 else 0
        expense_ratio = (total_expense / total_income * 100) if total_income > 0 else 0
        
        # Average transaction
        avg_transaction = (total_income + total_expense) / len(records) if records else 0
        
        # Most recent activity
        most_recent = max([r.date for r in records]) if records else None
        
        return {
            "savings_rate": round(savings_rate, 2),
            "expense_ratio": round(expense_ratio, 2),
            "average_transaction": round(avg_transaction, 2),
            "most_recent_activity": most_recent
        }

    @staticmethod
    def get_recent_transactions(
        db: Session,
        user_id: int,
        limit: int = 10
    ) -> List[Dict]:
        """Get most recent transactions"""
        records = db.query(FinancialRecord).filter(
            FinancialRecord.user_id == user_id
        ).order_by(FinancialRecord.date.desc()).limit(limit).all()
        
        return [
            {
                "id": r.id,
                "category": r.category,
                "amount": r.amount,
                "record_type": r.record_type,
                "date": r.date,
                "notes": r.notes
            }
            for r in records
        ]

    @staticmethod
    def get_trends(
        db: Session,
        user_id: int,
        period: str = "monthly",
        months_back: int = 6,
        end_date: Optional[datetime] = None
    ) -> List[Dict]:
        """
        Get income/expense trends over time
        period: 'daily', 'weekly', or 'monthly'
        """
        if not end_date:
            end_date = datetime.utcnow()
        
        # Calculate start date
        if period == "daily":
            start_date = end_date - timedelta(days=30)
        elif period == "weekly":
            start_date = end_date - timedelta(weeks=12)
        else:  # monthly
            start_date = end_date - timedelta(days=months_back * 30)
        
        records = db.query(FinancialRecord).filter(
            (FinancialRecord.user_id == user_id) &
            (FinancialRecord.date >= start_date) &
            (FinancialRecord.date <= end_date)
        ).all()
        
        # Group records by period
        trends = defaultdict(lambda: {"income": 0, "expense": 0})
        
        for record in records:
            if period == "daily":
                key = record.date.strftime("%Y-%m-%d")
            elif period == "weekly":
                # ISO week format
                key = record.date.strftime("%Y-W%U")
            else:  # monthly
                key = record.date.strftime("%Y-%m")
            
            if record.record_type == "income":
                trends[key]["income"] += record.amount
            else:
                trends[key]["expense"] += record.amount
        
        # Sort and format results
        result = []
        for period_key in sorted(trends.keys()):
            data = trends[period_key]
            result.append({
                "period": period_key,
                "income": round(data["income"], 2),
                "expense": round(data["expense"], 2),
                "net": round(data["income"] - data["expense"], 2)
            })
        
        return result

    @staticmethod
    def get_spending_patterns(
        db: Session,
        user_id: int,
        start_date: Optional[datetime] = None,
        end_date: Optional[datetime] = None,
        top_n: int = 5
    ) -> Dict:
        """Analyze spending patterns and find anomalies"""
        query = db.query(FinancialRecord).filter(
            (FinancialRecord.user_id == user_id) &
            (FinancialRecord.record_type == "expense")
        )
        
        if start_date:
            query = query.filter(FinancialRecord.date >= start_date)
        
        if end_date:
            query = query.filter(FinancialRecord.date <= end_date)
        
        records = query.all()
        
        # Get category breakdown
        category_breakdown = DashboardService.get_category_breakdown(
            db, user_id, start_date, end_date, "expense"
        )
        
        # Sort by expense and get top N
        top_categories = sorted(
            category_breakdown,
            key=lambda x: x["expense"],
            reverse=True
        )[:top_n]
        
        # Calculate average spending
        total_expense = sum(r.amount for r in records)
        avg_spending = total_expense / len(records) if records else 0
        
        # Calculate variance/standard deviation
        expenses = [r.amount for r in records]
        variance = statistics.variance(expenses) if len(expenses) > 1 else 0
        
        # Find unusual transactions (outliers: > 2 std dev from mean)
        std_dev = statistics.stdev(expenses) if len(expenses) > 1 else 0
        threshold = avg_spending + (2 * std_dev)
        
        unusual = []
        for record in records:
            if record.amount > threshold:
                unusual.append({
                    "id": record.id,
                    "category": record.category,
                    "amount": record.amount,
                    "record_type": record.record_type,
                    "date": record.date,
                    "notes": record.notes
                })
        
        unusual.sort(key=lambda x: x["amount"], reverse=True)
        
        return {
            "top_categories": top_categories,
            "most_expensive_category": top_categories[0] if top_categories else None,
            "average_category_spending": round(avg_spending, 2),
            "category_variance": round(variance, 2),
            "unusual_transactions": unusual
        }

    @staticmethod
    def get_complete_overview(
        db: Session,
        user_id: int,
        start_date: Optional[datetime] = None,
        end_date: Optional[datetime] = None
    ) -> Dict:
        """Get complete dashboard overview with all metrics"""
        summary = DashboardService.get_dashboard_summary(db, user_id, start_date, end_date)
        health = DashboardService.get_health_indicators(db, user_id, start_date, end_date)
        categories = DashboardService.get_category_breakdown(db, user_id, start_date, end_date)
        recent = DashboardService.get_recent_transactions(db, user_id, limit=10)
        
        period_str = DashboardService._format_period(start_date, end_date)
        
        return {
            "period": period_str,
            "summary": summary,
            "health_indicators": health,
            "categories": categories,
            "recent_transactions": recent
        }

    @staticmethod
    def get_comparison(
        db: Session,
        user_id: int,
        current_start: datetime,
        current_end: datetime,
        previous_start: datetime,
        previous_end: datetime
    ) -> Dict:
        """Compare two periods"""
        current = DashboardService.get_dashboard_summary(
            db, user_id, current_start, current_end
        )
        previous = DashboardService.get_dashboard_summary(
            db, user_id, previous_start, previous_end
        )
        
        # Calculate percentage changes
        income_change = DashboardService._calc_percentage_change(
            previous["total_income"],
            current["total_income"]
        )
        expense_change = DashboardService._calc_percentage_change(
            previous["total_expense"],
            current["total_expense"]
        )
        net_change = DashboardService._calc_percentage_change(
            previous["net_balance"],
            current["net_balance"]
        )
        transaction_change = DashboardService._calc_percentage_change(
            previous["total_transactions"],
            current["total_transactions"]
        )
        
        return {
            "current_period": current["time_period"],
            "previous_period": previous["time_period"],
            "income_change": round(income_change, 2),
            "expense_change": round(expense_change, 2),
            "net_change": round(net_change, 2),
            "transaction_change": round(transaction_change, 2),
            "current_metrics": current,
            "previous_metrics": previous
        }

    @staticmethod
    def _calc_percentage_change(old_value: float, new_value: float) -> float:
        """Calculate percentage change between two values"""
        if old_value == 0:
            return 100.0 if new_value > 0 else 0.0
        return ((new_value - old_value) / old_value) * 100

    @staticmethod
    def _format_period(start_date: Optional[datetime], end_date: Optional[datetime]) -> str:
        """Format period as readable string"""
        if not start_date and not end_date:
            return "All time"
        
        if start_date and end_date:
            return f"{start_date.strftime('%Y-%m-%d')} to {end_date.strftime('%Y-%m-%d')}"
        elif start_date:
            return f"From {start_date.strftime('%Y-%m-%d')}"
        else:
            return f"Until {end_date.strftime('%Y-%m-%d')}"
