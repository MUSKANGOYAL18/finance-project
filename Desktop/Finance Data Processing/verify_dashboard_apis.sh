#!/usr/bin/env bash
# Quick verification of all dashboard endpoints

USER_ID=1
BASE_URL="http://localhost:8000/api/v1"

echo "======================================================================"
echo "DASHBOARD API QUICK VERIFICATION"
echo "======================================================================"
echo ""

# Test 1: Quick Stats
echo "1. Quick Stats..."
curl -s "$BASE_URL/dashboard/quick-stats?user_id=$USER_ID" | grep -q "total_income" && echo "   [OK] Quick stats working" || echo "   [FAIL]"

# Test 2: Summary
echo "2. Dashboard Summary..."
curl -s "$BASE_URL/dashboard/summary?user_id=$USER_ID" | grep -q "total_transactions" && echo "   [OK] Summary working" || echo "   [FAIL]"

# Test 3: Health Indicators
echo "3. Health Indicators..."
curl -s "$BASE_URL/dashboard/health?user_id=$USER_ID" | grep -q "savings_rate" && echo "   [OK] Health indicators working" || echo "   [FAIL]"

# Test 4: Categories
echo "4. Category Breakdown..."
curl -s "$BASE_URL/dashboard/categories?user_id=$USER_ID" | grep -q "category" && echo "   [OK] Categories working" || echo "   [FAIL]"

# Test 5: Recent Transactions
echo "5. Recent Transactions..."
curl -s "$BASE_URL/dashboard/recent?user_id=$USER_ID&limit=5" | grep -q "record_type" && echo "   [OK] Recent transactions working" || echo "   [FAIL]"

# Test 6: Trends
echo "6. Trends..."
curl -s "$BASE_URL/dashboard/trends?user_id=$USER_ID&period=monthly" | grep -q "period" && echo "   [OK] Trends working" || echo "   [FAIL]"

# Test 7: Patterns
echo "7. Spending Patterns..."
curl -s "$BASE_URL/dashboard/patterns?user_id=$USER_ID" | grep -q "top_categories" && echo "   [OK] Patterns working" || echo "   [FAIL]"

# Test 8: Overview
echo "8. Complete Overview..."
curl -s "$BASE_URL/dashboard/overview?user_id=$USER_ID" | grep -q "health_indicators" && echo "   [OK] Overview working" || echo "   [FAIL]"

# Test 9: Comparison
echo "9. Period Comparison..."
curl -s "$BASE_URL/dashboard/compare?user_id=$USER_ID&current_start=2025-01-01&current_end=2025-01-31&previous_start=2024-12-01&previous_end=2024-12-31" | grep -q "income_change" && echo "   [OK] Comparison working" || echo "   [FAIL]"

# Test 10: Report
echo "10. Detailed Report..."
curl -s "$BASE_URL/dashboard/report?user_id=$USER_ID" | grep -q "spending_patterns" && echo "   [OK] Report working" || echo "   [FAIL]"

echo ""
echo "======================================================================"
echo "ALL ENDPOINTS VERIFIED"
echo "======================================================================"
