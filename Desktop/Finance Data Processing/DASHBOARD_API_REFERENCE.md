# Dashboard Summary APIs - Complete Reference

## Overview

The Finance Dashboard Backend provides comprehensive APIs for aggregated financial data visualization. These endpoints are designed specifically for dashboard and reporting use cases, providing pre-calculated, business-ready metrics rather than raw transaction data.

## API Endpoints

All endpoints are prefixed with `/api/v1/dashboard`

### 1. Quick Stats `GET /dashboard/quick-stats`

**Purpose:** Lightweight endpoint for dashboard widgets and header displays.

**Query Parameters:**
- `user_id` (required): The user ID

**Response:**
```json
{
  "total_income": 5500.0,
  "total_expense": 1875.0,
  "net_balance": 3625.0,
  "total_transactions": 9,
  "savings_rate": 65.9,
  "expense_ratio": 34.1
}
```

**Use Cases:**
- Dashboard header metrics
- Widget displays
- Quick financial overview

**Example:**
```bash
curl "http://localhost:8000/api/v1/dashboard/quick-stats?user_id=1"
```

---

### 2. Dashboard Summary `GET /dashboard/summary`

**Purpose:** High-level financial summary with totals and transaction counts.

**Query Parameters:**
- `user_id` (required): The user ID
- `start_date` (optional): Filter from this date
- `end_date` (optional): Filter until this date

**Response:**
```json
{
  "total_income": 5500.0,
  "total_expense": 1875.0,
  "net_balance": 3625.0,
  "total_transactions": 9,
  "income_count": 2,
  "expense_count": 7,
  "time_period": "All time"
}
```

**Use Cases:**
- Dashboard main metrics
- Period-based summaries
- Financial overview cards

**Example:**
```bash
curl "http://localhost:8000/api/v1/dashboard/summary?user_id=1&start_date=2025-01-01&end_date=2025-01-31"
```

---

### 3. Health Indicators `GET /dashboard/health`

**Purpose:** Calculate financial health metrics and ratios.

**Query Parameters:**
- `user_id` (required): The user ID
- `start_date` (optional): Filter from this date
- `end_date` (optional): Filter until this date

**Response:**
```json
{
  "savings_rate": 65.9,
  "expense_ratio": 34.1,
  "average_transaction": 640.28,
  "most_recent_activity": "2025-01-25T15:30:00"
}
```

**Metrics Explained:**
- **Savings Rate**: Percentage of income saved (net/income * 100)
- **Expense Ratio**: Percentage of income spent (expense/income * 100)
- **Average Transaction**: Average transaction amount across all transactions
- **Most Recent Activity**: Date of the latest transaction

**Use Cases:**
- Financial health dashboard
- KPI indicators
- Performance monitoring

**Example:**
```bash
curl "http://localhost:8000/api/v1/dashboard/health?user_id=1"
```

---

### 4. Category Breakdown `GET /dashboard/categories`

**Purpose:** Spending and income breakdown by category with percentages.

**Query Parameters:**
- `user_id` (required): The user ID
- `start_date` (optional): Filter from this date
- `end_date` (optional): Filter until this date
- `record_type` (optional): Filter by 'income' or 'expense'

**Response:**
```json
[
  {
    "category": "Rent",
    "income": 0.0,
    "expense": 1200.0,
    "net": -1200.0,
    "transaction_count": 1,
    "percentage_of_total": 64.0
  },
  {
    "category": "Groceries",
    "income": 0.0,
    "expense": 330.0,
    "net": -330.0,
    "transaction_count": 2,
    "percentage_of_total": 17.6
  },
  {
    "category": "Salary",
    "income": 5500.0,
    "expense": 0.0,
    "net": 5500.0,
    "transaction_count": 1,
    "percentage_of_total": 100.0
  }
]
```

**Use Cases:**
- Pie/donut charts
- Top spending categories
- Category comparison views
- Budget allocation visualization

**Example:**
```bash
curl "http://localhost:8000/api/v1/dashboard/categories?user_id=1&record_type=expense"
```

---

### 5. Recent Transactions `GET /dashboard/recent`

**Purpose:** Get most recent transactions for activity feed.

**Query Parameters:**
- `user_id` (required): The user ID
- `limit` (optional): Number of transactions to return (1-100, default 10)

**Response:**
```json
[
  {
    "id": 9,
    "category": "Transport",
    "amount": 100.0,
    "record_type": "expense",
    "date": "2025-01-25T00:00:00",
    "notes": "Fuel"
  },
  {
    "id": 8,
    "category": "Entertainment",
    "amount": 75.0,
    "record_type": "expense",
    "date": "2025-01-20T00:00:00",
    "notes": "Restaurant"
  }
]
```

**Use Cases:**
- Activity feeds
- Recent transactions widget
- Transaction history view
- Timeline displays

**Example:**
```bash
curl "http://localhost:8000/api/v1/dashboard/recent?user_id=1&limit=5"
```

---

### 6. Trends Analysis `GET /dashboard/trends`

**Purpose:** Income and expense trends over time for visualization.

**Query Parameters:**
- `user_id` (required): The user ID
- `period` (optional): 'daily', 'weekly', or 'monthly' (default: monthly)
- `months_back` (optional): Number of months to include (1-24, default: 6)

**Response:**
```json
[
  {
    "period": "2024-11",
    "income": 0.0,
    "expense": 0.0,
    "net": 0.0
  },
  {
    "period": "2024-12",
    "income": 0.0,
    "expense": 0.0,
    "net": 0.0
  },
  {
    "period": "2025-01",
    "income": 5500.0,
    "expense": 1875.0,
    "net": 3625.0
  }
]
```

**Use Cases:**
- Line charts (income vs expenses)
- Trend analysis
- Historical comparison
- Financial forecast visualization

**Example:**
```bash
curl "http://localhost:8000/api/v1/dashboard/trends?user_id=1&period=monthly&months_back=6"
```

---

### 7. Spending Patterns `GET /dashboard/patterns`

**Purpose:** Analyze spending patterns and identify unusual transactions (anomalies).

**Query Parameters:**
- `user_id` (required): The user ID
- `start_date` (optional): Filter from this date
- `end_date` (optional): Filter until this date
- `top_n` (optional): Number of top categories to return (1-20, default: 5)

**Response:**
```json
{
  "top_categories": [
    {
      "category": "Rent",
      "income": 0.0,
      "expense": 1200.0,
      "net": -1200.0,
      "transaction_count": 1,
      "percentage_of_total": 64.0
    }
  ],
  "most_expensive_category": {
    "category": "Rent",
    "income": 0.0,
    "expense": 1200.0,
    "net": -1200.0,
    "transaction_count": 1,
    "percentage_of_total": 64.0
  },
  "average_category_spending": 937.5,
  "category_variance": 368901.25,
  "unusual_transactions": [
    {
      "id": 3,
      "category": "Rent",
      "amount": 1200.0,
      "record_type": "expense",
      "date": "2025-01-03T00:00:00",
      "notes": "Monthly rent"
    }
  ]
}
```

**Anomaly Detection:**
- Transactions > 2 standard deviations from mean are flagged

**Use Cases:**
- Spending pattern analysis
- Anomaly detection
- Top categories identification
- Budget alerts

**Example:**
```bash
curl "http://localhost:8000/api/v1/dashboard/patterns?user_id=1&top_n=10"
```

---

### 8. Complete Overview `GET /dashboard/overview`

**Purpose:** Single endpoint combining all dashboard metrics.

**Query Parameters:**
- `user_id` (required): The user ID
- `start_date` (optional): Filter from this date
- `end_date` (optional): Filter until this date

**Response:**
```json
{
  "period": "All time",
  "summary": {
    "total_income": 5500.0,
    "total_expense": 1875.0,
    "net_balance": 3625.0,
    "total_transactions": 9,
    "income_count": 2,
    "expense_count": 7,
    "time_period": "All time"
  },
  "health_indicators": {
    "savings_rate": 65.9,
    "expense_ratio": 34.1,
    "average_transaction": 640.28,
    "most_recent_activity": "2025-01-25T15:30:00"
  },
  "categories": [ /* array of category breakdowns */ ],
  "recent_transactions": [ /* array of recent transactions */ ]
}
```

**Use Cases:**
- Main dashboard page
- Comprehensive financial view
- Single API call for all metrics
- Performance-optimized dashboard loading

**Example:**
```bash
curl "http://localhost:8000/api/v1/dashboard/overview?user_id=1"
```

---

### 9. Period Comparison `GET /dashboard/compare`

**Purpose:** Compare financial metrics between two time periods (MoM, YoY).

**Query Parameters:**
- `user_id` (required): The user ID
- `current_start` (required): Start of current period
- `current_end` (required): End of current period
- `previous_start` (required): Start of previous period
- `previous_end` (required): End of previous period

**Response:**
```json
{
  "current_period": "2025-01-01 to 2025-01-31",
  "previous_period": "2024-12-01 to 2024-12-31",
  "income_change": 0.0,
  "expense_change": 0.0,
  "net_change": 0.0,
  "transaction_change": 0.0,
  "current_metrics": { /* summary for current period */ },
  "previous_metrics": { /* summary for previous period */ }
}
```

**Use Cases:**
- Month-over-month (MoM) analysis
- Year-over-year (YoY) comparison
- Period-based KPI tracking
- Financial performance comparison

**Example:**
```bash
curl "http://localhost:8000/api/v1/dashboard/compare?user_id=1&current_start=2025-01-01&current_end=2025-01-31&previous_start=2024-12-01&previous_end=2024-12-31"
```

---

### 10. Detailed Report `GET /dashboard/report`

**Purpose:** Comprehensive dashboard report with all analysis and optional trends.

**Query Parameters:**
- `user_id` (required): The user ID
- `start_date` (optional): Filter from this date
- `end_date` (optional): Filter until this date
- `include_trends` (optional): Include trend data (default: false)

**Response:**
```json
{
  "period": "All time",
  "summary": { /* financial summary */ },
  "health_indicators": { /* health metrics */ },
  "categories": [ /* category breakdown */ ],
  "top_transactions": [ /* recent transactions */ ],
  "spending_patterns": { /* pattern analysis */ },
  "trends": { /* optional trend data */ }
}
```

**Use Cases:**
- Export/generate dashboards
- Email reports
- PDF generation
- Comprehensive financial analysis

**Example:**
```bash
curl "http://localhost:8000/api/v1/dashboard/report?user_id=1&include_trends=true"
```

---

## Backend Design Patterns

### 1. Service Layer Architecture

All aggregation logic is implemented in [app/services/dashboard_service.py](app/services/dashboard_service.py):

- **`get_dashboard_summary()`** - High-level totals
- **`get_health_indicators()`** - Financial ratios and metrics
- **`get_category_breakdown()`** - Per-category aggregation
- **`get_recent_transactions()`** - Recent activity
- **`get_trends()`** - Historical trends
- **`get_spending_patterns()`** - Pattern analysis and anomalies
- **`get_complete_overview()`** - Unified view
- **`get_comparison()`** - Period comparison

### 2. Query Optimization

- Entity relationships leverage SQLAlchemy's ORM efficiently
- Single database queries with in-memory aggregation for small datasets
- Proper indexing on frequently filtered columns (user_id, date, category)

### 3. Data Structure

Financial records with:
- Amount (expense/income)
- Type (income/expense enum)
- Category (user-defined string)
- Date (timestamp)
- User relationship (many-to-one)

### 4. Calculation Methods

**Savings Rate:** `(net_income / total_income) * 100`

**Expense Ratio:** `(total_expense / total_income) * 100`

**Anomaly Detection:** Transactions > `mean + (2 × standard_deviation)`

**Percentage by Category:** Category total / Overall total × 100

---

## Frontend Integration Examples

### React Hook Example

```jsx
import { useEffect, useState } from 'react';

function Dashboard() {
  const [overview, setOverview] = useState(null);
  const [trends, setTrends] = useState(null);

  useEffect(() => {
    // Get complete overview
    fetch(`/api/v1/dashboard/overview?user_id=${userId}`)
      .then(r => r.json())
      .then(setOverview);

    // Get trends for chart
    fetch(`/api/v1/dashboard/trends?user_id=${userId}&period=monthly`)
      .then(r => r.json())
      .then(setTrends);
  }, [userId]);

  return (
    <div>
      <TrendChart data={trends} />
      <CategoryPie data={overview.categories} />
      <HealthCard metrics={overview.health_indicators} />
      <RecentActivity transactions={overview.recent_transactions} />
    </div>
  );
}
```

---

## Performance Considerations

1. **Caching:** Consider caching dashboard summaries for 5-15 minutes
2. **Pagination:** Recent transactions endpoint uses limit parameter
3. **Date Filtering:** Always filter by date range when available
4. **Async Loading:** Load endpoints in parallel for quick dashboard display
5. **Database Indices:** Ensure indices on user_id and date columns

---

## Error Handling

All endpoints return standard HTTP status codes:

- **200 OK** - Successful response
- **400 Bad Request** - Invalid parameters
- **404 Not Found** - Resource not found
- **500 Internal Server Error** - Server error

Error response format:
```json
{
  "detail": "Error message describing what went wrong"
}
```

---

## Testing Dashboard APIs

See [test_dashboard_apis.py](test_dashboard_apis.py) for comprehensive test examples covering all endpoints.

---

## Future Enhancements

1. **Budget Management** - Compare actual vs budgeted spending
2. **Forecasting** - Predict future spending based on trends
3. **Recurring Transactions** - Identify and aggregate recurring patterns
4. **Export Formats** - CSV, PDF, Excel exports
5. **Custom Date Ranges** - Fiscal year, custom periods
6. **Multi-currency** - Support for currency conversion
7. **Real-time Notifications** - Budget alerts and anomalies
8. **Collaborative Dashboards** - Shared family/business finances

---

## API Documentation

**Swagger UI:** http://localhost:8000/docs

**ReDoc:** http://localhost:8000/redoc

---

**Version:** 1.0.0  
**Last Updated:** 2025-01-25
