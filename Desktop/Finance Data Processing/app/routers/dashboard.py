from datetime import datetime
from typing import Optional, List

from fastapi import APIRouter, Depends, HTTPException, Query, Request
from sqlalchemy.orm import Session

from app.database import get_db
from app.models.user import User
from app.services.dashboard_service import DashboardService
from app.schemas.dashboard import (
    DashboardSummary,
    DashboardOverview,
    CategoryBreakdown,
    RecentTransaction,
    TrendDataPoint,
    FinancialHealthIndicator,
    SpendingPatternAnalysis,
    ComparisonPeriod,
    DetailedDashboardReport,
)
from app.core.authorization import get_current_user_from_request, has_user_permission
from app.core.rbac import Permission

router = APIRouter(prefix="/dashboard", tags=["Dashboard"])


def _require_analytics(user: User):
    """Shared auth check — raises 403 if user lacks ANALYTICS_READ."""
    if not has_user_permission(user, Permission.ANALYTICS_READ):
        raise HTTPException(403, detail=f"Requires: {Permission.ANALYTICS_READ.value}")


# ── Endpoints ──────────────────────────────────────────────────────────────────

@router.get("/summary", response_model=DashboardSummary)
def get_dashboard_summary(
    request: Request,
    start_date: Optional[datetime] = Query(None),
    end_date: Optional[datetime] = Query(None),
    db: Session = Depends(get_db),
    user: User = Depends(get_current_user_from_request),
):
    _require_analytics(user)
    return DashboardService.get_dashboard_summary(db, user.id, start_date, end_date)


@router.get("/health", response_model=FinancialHealthIndicator)
def get_health_indicators(
    request: Request,
    start_date: Optional[datetime] = Query(None),
    end_date: Optional[datetime] = Query(None),
    db: Session = Depends(get_db),
    user: User = Depends(get_current_user_from_request),
):
    _require_analytics(user)
    return DashboardService.get_health_indicators(db, user.id, start_date, end_date)


@router.get("/categories", response_model=List[CategoryBreakdown])
def get_category_breakdown(
    request: Request,
    start_date: Optional[datetime] = Query(None),
    end_date: Optional[datetime] = Query(None),
    record_type: Optional[str] = Query(None),
    db: Session = Depends(get_db),
    user: User = Depends(get_current_user_from_request),
):
    _require_analytics(user)
    return DashboardService.get_category_breakdown(db, user.id, start_date, end_date, record_type)


@router.get("/recent", response_model=List[RecentTransaction])
def get_recent_transactions(
    request: Request,
    limit: int = Query(10, ge=1, le=100),
    db: Session = Depends(get_db),
    user: User = Depends(get_current_user_from_request),
):
    _require_analytics(user)
    return DashboardService.get_recent_transactions(db, user.id, limit)


@router.get("/trends", response_model=List[TrendDataPoint])
def get_trends(
    request: Request,
    period: str = Query("monthly", pattern="^(daily|weekly|monthly)$"),
    months_back: int = Query(6, ge=1, le=24),
    db: Session = Depends(get_db),
    user: User = Depends(get_current_user_from_request),
):
    _require_analytics(user)
    return DashboardService.get_trends(db, user.id, period, months_back)


@router.get("/patterns", response_model=SpendingPatternAnalysis)
def get_spending_patterns(
    request: Request,
    start_date: Optional[datetime] = Query(None),
    end_date: Optional[datetime] = Query(None),
    top_n: int = Query(5, ge=1, le=20),
    db: Session = Depends(get_db),
    user: User = Depends(get_current_user_from_request),
):
    _require_analytics(user)
    return DashboardService.get_spending_patterns(db, user.id, start_date, end_date, top_n)


@router.get("/overview", response_model=DashboardOverview)
def get_complete_overview(
    request: Request,
    start_date: Optional[datetime] = Query(None),
    end_date: Optional[datetime] = Query(None),
    db: Session = Depends(get_db),
    user: User = Depends(get_current_user_from_request),
):
    _require_analytics(user)
    return DashboardService.get_complete_overview(db, user.id, start_date, end_date)


@router.get("/compare", response_model=ComparisonPeriod)
def compare_periods(
    request: Request,
    current_start: datetime = Query(...),
    current_end: datetime = Query(...),
    previous_start: datetime = Query(...),
    previous_end: datetime = Query(...),
    db: Session = Depends(get_db),
    user: User = Depends(get_current_user_from_request),
):
    _require_analytics(user)
    return DashboardService.get_comparison(
        db, user.id, current_start, current_end, previous_start, previous_end
    )


@router.get("/report", response_model=DetailedDashboardReport)
def get_detailed_report(
    request: Request,
    start_date: Optional[datetime] = Query(None),
    end_date: Optional[datetime] = Query(None),
    include_trends: bool = Query(False),
    db: Session = Depends(get_db),
    user: User = Depends(get_current_user_from_request),
):
    _require_analytics(user)

    overview = DashboardService.get_complete_overview(db, user.id, start_date, end_date)
    patterns = DashboardService.get_spending_patterns(db, user.id, start_date, end_date)

    trends = None
    if include_trends:
        if start_date and end_date:
            days = (end_date - start_date).days
            period = "daily" if days <= 30 else "weekly" if days <= 90 else "monthly"
        else:
            period = "monthly"
        trends = DashboardService.get_trends(db, user.id, period)

    return {
        "period": overview["period"],
        "summary": overview["summary"],
        "health_indicators": overview["health_indicators"],
        "categories": overview["categories"],
        "top_transactions": overview["recent_transactions"],
        "spending_patterns": patterns,
        "trends": {"data": trends} if trends else None,
    }


@router.get("/quick-stats")
def get_quick_stats(
    user_id: int = Query(...),
    db: Session = Depends(get_db),
):
    try:
        summary = DashboardService.get_dashboard_summary(db, user_id)
        health  = DashboardService.get_health_indicators(db, user_id)
        return {
            "total_income":       summary["total_income"],
            "total_expense":      summary["total_expense"],
            "net_balance":        summary["net_balance"],
            "total_transactions": summary["total_transactions"],
            "savings_rate":       health["savings_rate"],
            "expense_ratio":      health["expense_ratio"],
        }
    except Exception as e:
        raise HTTPException(500, detail=f"Error fetching quick stats: {e}")