from datetime import datetime
from enum import Enum
from typing import Any, Dict, List, Optional

from pydantic import BaseModel, Field


class TimePeriod(str, Enum):
    DAILY   = "daily"
    WEEKLY  = "weekly"
    MONTHLY = "monthly"


class TrendDataPoint(BaseModel):
    period:  str
    income:  float = 0.0
    expense: float = 0.0
    net:     float = 0.0


class DailyTrend(BaseModel):
    period_type: str = "daily"
    data:        List[TrendDataPoint]
    total_days:  int


class WeeklyTrend(BaseModel):
    period_type: str = "weekly"
    data:        List[TrendDataPoint]
    total_weeks: int


class MonthlyTrend(BaseModel):
    period_type:  str = "monthly"
    data:         List[TrendDataPoint]
    total_months: int


class CategoryBreakdown(BaseModel):
    category:           str
    income:             float = 0.0
    expense:            float = 0.0
    net:                float = 0.0
    transaction_count:  int
    percentage_of_total: float


class RecentTransaction(BaseModel):
    id:          int
    category:    str
    amount:      float
    record_type: str
    date:        datetime
    notes:       Optional[str] = None


class FinancialHealthIndicator(BaseModel):
    savings_rate:         float
    expense_ratio:        float
    average_transaction:  float
    most_recent_activity: Optional[datetime] = None


class DashboardSummary(BaseModel):
    total_income:      float
    total_expense:     float
    net_balance:       float
    total_transactions: int
    income_count:      int
    expense_count:     int
    time_period:       str


class DashboardOverview(BaseModel):
    period:              str
    summary:             DashboardSummary
    health_indicators:   FinancialHealthIndicator
    categories:          List[CategoryBreakdown]
    recent_transactions: List[RecentTransaction]


class DashboardTrendResponse(BaseModel):
    period:            str
    summary:           DashboardSummary
    health_indicators: FinancialHealthIndicator
    trend:             TrendDataPoint
    categories:        List[CategoryBreakdown]


class SpendingPatternAnalysis(BaseModel):
    top_categories:           List[CategoryBreakdown]
    most_expensive_category:  Optional[CategoryBreakdown] = None
    average_category_spending: float
    category_variance:        float
    unusual_transactions:     List[RecentTransaction] = []


class ComparisonPeriod(BaseModel):
    current_period:   str
    previous_period:  str
    income_change:    float
    expense_change:   float
    net_change:       float
    transaction_change: float
    current_metrics:  Optional[DashboardSummary] = None
    previous_metrics: Optional[DashboardSummary] = None


class DetailedDashboardReport(BaseModel):
    period:            str
    summary:           DashboardSummary
    health_indicators: FinancialHealthIndicator
    categories:        List[CategoryBreakdown]
    top_transactions:  List[RecentTransaction]
    spending_patterns: SpendingPatternAnalysis
    trends:            Optional[Dict[str, Any]] = None