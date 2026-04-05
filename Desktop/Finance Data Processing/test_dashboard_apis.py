#!/usr/bin/env python3
"""
Dashboard APIs Comprehensive Test
Tests all dashboard endpoints with sample data
"""

import requests
import json
from datetime import datetime, timedelta
import sys
import time
import random

BASE_URL = "http://localhost:8000/api/v1"

def print_header(text):
    print("\n" + "=" * 80)
    print(text)
    print("=" * 80)

def print_section(text):
    print("\n" + text)
    print("-" * 80)

def setup_test_data():
    """Create test data for dashboard testing"""
    print_header("SETUP TEST DATA")
    
    # Create a test user with unique identifier
    unique_id = str(int(time.time() * 1000) % 1000000)
    user_data = {
        "username": f"dashtest_{unique_id}",
        "email": f"dash_{unique_id}@test.com",
        "password": "Pass1"
    }
    user_response = requests.post(f"{BASE_URL}/users", json=user_data)
    
    if user_response.status_code not in [200, 201]:
        print(f"Error creating user: {user_response.status_code}")
        print(f"Response: {user_response.text}")
        return None
    
    user_id = user_response.json()["id"]
    print(f"Created test user: ID={user_id}")
    
    # Create test financial records
    today = datetime.utcnow().date()
    
    records = [
        # INCOME
        {"amount": 5000, "record_type": "income", "category": "Salary", "date": (today - timedelta(days=30)).isoformat(), "notes": "Monthly salary"},
        {"amount": 500, "record_type": "income", "category": "Freelance", "date": (today - timedelta(days=15)).isoformat(), "notes": "Freelance work"},
        
        # RENT & HOUSING
        {"amount": 1200, "record_type": "expense", "category": "Rent", "date": (today - timedelta(days=28)).isoformat(), "notes": "Monthly rent"},
        
        # GROCERIES
        {"amount": 150, "record_type": "expense", "category": "Groceries", "date": (today - timedelta(days=20)).isoformat(), "notes": "Groceries"},
        {"amount": 180, "record_type": "expense", "category": "Groceries", "date": (today - timedelta(days=14)).isoformat(), "notes": "Groceries"},
        
        # UTILITIES
        {"amount": 120, "record_type": "expense", "category": "Utilities", "date": (today - timedelta(days=25)).isoformat(), "notes": "Electric"},
        
        # ENTERTAINMENT
        {"amount": 50, "record_type": "expense", "category": "Entertainment", "date": (today - timedelta(days=10)).isoformat(), "notes": "Movie"},
        {"amount": 75, "record_type": "expense", "category": "Entertainment", "date": (today - timedelta(days=5)).isoformat(), "notes": "Restaurant"},
        
        # TRANSPORT
        {"amount": 100, "record_type": "expense", "category": "Transport", "date": (today - timedelta(days=3)).isoformat(), "notes": "Fuel"},
    ]
    
    for i, record in enumerate(records):
        response = requests.post(f"{BASE_URL}/records?user_id={user_id}", json=record)
        if response.status_code == 200:
            print(f"  [{i+1}/{len(records)}] {record['record_type']:7} {record['category']:15} ${record['amount']:>8.2f}")
    
    return user_id

def test_quick_stats(user_id):
    """Test quick stats endpoint"""
    print_section("1. QUICK STATS (Lightweight dashboard widget)")
    
    response = requests.get(f"{BASE_URL}/dashboard/quick-stats?user_id={user_id}")
    
    if response.status_code == 200:
        data = response.json()
        print(f"Total Income:        ${data['total_income']:>10.2f}")
        print(f"Total Expense:       ${data['total_expense']:>10.2f}")
        print(f"Net Balance:         ${data['net_balance']:>10.2f}")
        print(f"Total Transactions:  {data['total_transactions']:>10}")
        print(f"Savings Rate:        {data['savings_rate']:>10.1f}%")
        print(f"Expense Ratio:       {data['expense_ratio']:>10.1f}%")
        print("[OK] Quick stats retrieved successfully")
        return True
    else:
        print(f"[FAIL] Status: {response.status_code}")
        return False

def test_summary(user_id):
    """Test dashboard summary endpoint"""
    print_section("2. DASHBOARD SUMMARY (Totals and counts)")
    
    response = requests.get(f"{BASE_URL}/dashboard/summary?user_id={user_id}")
    
    if response.status_code == 200:
        data = response.json()
        print(f"Total Income:      ${data['total_income']:.2f}")
        print(f"Total Expense:     ${data['total_expense']:.2f}")
        print(f"Net Balance:       ${data['net_balance']:.2f}")
        print(f"Transactions:      {data['total_transactions']}")
        print(f"Income Count:      {data['income_count']}")
        print(f"Expense Count:     {data['expense_count']}")
        print(f"Period:            {data['time_period']}")
        print("[OK] Summary retrieved successfully")
        return True
    else:
        print(f"[FAIL] Status: {response.status_code}")
        return False

def test_health_indicators(user_id):
    """Test health indicators endpoint"""
    print_section("3. FINANCIAL HEALTH INDICATORS (Ratios and metrics)")
    
    response = requests.get(f"{BASE_URL}/dashboard/health?user_id={user_id}")
    
    if response.status_code == 200:
        data = response.json()
        print(f"Savings Rate:           {data['savings_rate']:.1f}%")
        print(f"Expense Ratio:          {data['expense_ratio']:.1f}%")
        print(f"Average Transaction:    ${data['average_transaction']:.2f}")
        print(f"Most Recent Activity:   {data['most_recent_activity'].split('T')[0] if data['most_recent_activity'] else 'N/A'}")
        print("[OK] Health indicators retrieved successfully")
        return True
    else:
        print(f"[FAIL] Status: {response.status_code}")
        return False

def test_categories(user_id):
    """Test category breakdown endpoint"""
    print_section("4. CATEGORY BREAKDOWN (Spending by category)")
    
    response = requests.get(f"{BASE_URL}/dashboard/categories?user_id={user_id}")
    
    if response.status_code == 200:
        data = response.json()
        print(f"Categories: {len(data)}\n")
        print(f"{'Category':<15} {'Income':>10} {'Expense':>10} {'Count':>5} {'%Total':>7}")
        print("-" * 60)
        for cat in sorted(data, key=lambda x: x['expense'], reverse=True):
            print(f"{cat['category']:<15} ${cat['income']:>9.2f} ${cat['expense']:>9.2f} {cat['transaction_count']:>5} {cat['percentage_of_total']:>6.1f}%")
        print("[OK] Categories retrieved successfully")
        return True
    else:
        print(f"[FAIL] Status: {response.status_code}")
        return False

def test_recent_transactions(user_id):
    """Test recent transactions endpoint"""
    print_section("5. RECENT TRANSACTIONS (Activity feed)")
    
    response = requests.get(f"{BASE_URL}/dashboard/recent?user_id={user_id}&limit=5")
    
    if response.status_code == 200:
        data = response.json()
        print(f"Recent Transactions: {len(data)}\n")
        print(f"{'Date':<12} {'Type':<8} {'Category':<15} {'Amount':>10}")
        print("-" * 50)
        for tx in data:
            date_str = tx['date'].split('T')[0]
            print(f"{date_str:<12} {tx['record_type']:<8} {tx['category']:<15} ${tx['amount']:>9.2f}")
        print("[OK] Recent transactions retrieved successfully")
        return True
    else:
        print(f"[FAIL] Status: {response.status_code}")
        return False

def test_trends(user_id):
    """Test trends endpoint"""
    print_section("6. TRENDS ANALYSIS (Monthly trends)")
    
    response = requests.get(f"{BASE_URL}/dashboard/trends?user_id={user_id}&period=monthly&months_back=3")
    
    if response.status_code == 200:
        data = response.json()
        print(f"Trend Data Points: {len(data)}\n")
        print(f"{'Period':<12} {'Income':>10} {'Expense':>10} {'Net':>10}")
        print("-" * 50)
        for trend in data:
            print(f"{trend['period']:<12} ${trend['income']:>9.2f} ${trend['expense']:>9.2f} ${trend['net']:>9.2f}")
        print("[OK] Trends retrieved successfully")
        return True
    else:
        print(f"[FAIL] Status: {response.status_code}")
        return False

def test_spending_patterns(user_id):
    """Test spending patterns endpoint"""
    print_section("7. SPENDING PATTERN ANALYSIS (Anomalies & patterns)")
    
    response = requests.get(f"{BASE_URL}/dashboard/patterns?user_id={user_id}&top_n=5")
    
    if response.status_code == 200:
        data = response.json()
        print(f"Top Categories:\n")
        for i, cat in enumerate(data['top_categories'][:3], 1):
            print(f"  {i}. {cat['category']:<15} ${cat['expense']:>10.2f}")
        
        print(f"\nAnalysis Metrics:")
        print(f"  Average Category Spending: ${data['average_category_spending']:.2f}")
        print(f"  Category Variance:         ${data['category_variance']:.2f}")
        print(f"  Unusual Transactions:      {len(data['unusual_transactions'])}")
        
        if data['unusual_transactions']:
            print(f"\n  Unusual Transactions (Outliers):")
            for tx in data['unusual_transactions'][:3]:
                print(f"    - {tx['category']:<15} ${tx['amount']:>10.2f}")
        
        print("[OK] Spending patterns retrieved successfully")
        return True
    else:
        print(f"[FAIL] Status: {response.status_code}")
        return False

def test_overview(user_id):
    """Test complete dashboard overview"""
    print_section("8. COMPLETE DASHBOARD OVERVIEW (Unified view)")
    
    response = requests.get(f"{BASE_URL}/dashboard/overview?user_id={user_id}")
    
    if response.status_code == 200:
        data = response.json()
        print(f"Period:                  {data['period']}")
        print(f"Total Transactions:      {data['summary']['total_transactions']}")
        print(f"Net Balance:             ${data['summary']['net_balance']:.2f}")
        print(f"Savings Rate:            {data['health_indicators']['savings_rate']:.1f}%")
        print(f"Categories:              {len(data['categories'])}")
        print(f"Recent Transactions:     {len(data['recent_transactions'])}")
        print("[OK] Overview retrieved successfully")
        return True
    else:
        print(f"[FAIL] Status: {response.status_code}")
        return False

def test_comparison(user_id):
    """Test period comparison"""
    print_section("9. PERIOD COMPARISON (Month-over-month analysis)")
    
    today = datetime.utcnow()
    current_start = today.replace(day=1)
    current_end = today
    previous_end = current_start - timedelta(days=1)
    previous_start = previous_end.replace(day=1)
    
    response = requests.get(
        f"{BASE_URL}/dashboard/compare",
        params={
            "user_id": user_id,
            "current_start": current_start.isoformat(),
            "current_end": current_end.isoformat(),
            "previous_start": previous_start.isoformat(),
            "previous_end": previous_end.isoformat()
        }
    )
    
    if response.status_code == 200:
        data = response.json()
        print(f"Current Period:   {data['current_period']}")
        print(f"Previous Period:  {data['previous_period']}\n")
        print(f"Income Change:       {data['income_change']:>8.1f}%")
        print(f"Expense Change:      {data['expense_change']:>8.1f}%")
        print(f"Net Balance Change:  {data['net_change']:>8.1f}%")
        print(f"Transaction Change:  {data['transaction_change']:>8.1f}%")
        print("[OK] Comparison retrieved successfully")
        return True
    else:
        print(f"[FAIL] Status: {response.status_code}")
        return False

def test_report(user_id):
    """Test detailed report"""
    print_section("10. DETAILED REPORT (Comprehensive analysis)")
    
    response = requests.get(f"{BASE_URL}/dashboard/report?user_id={user_id}&include_trends=true")
    
    if response.status_code == 200:
        data = response.json()
        print(f"Report Period:              {data['period']}")
        print(f"Total Transactions:         {data['summary']['total_transactions']}")
        print(f"Net Balance:                ${data['summary']['net_balance']:.2f}")
        print(f"Savings Rate:               {data['health_indicators']['savings_rate']:.1f}%")
        print(f"Categories Analyzed:        {len(data['categories'])}")
        print(f"Top Transactions:           {len(data['top_transactions'])}")
        print(f"Top Spending Categories:    {len(data['spending_patterns']['top_categories'])}")
        if data['trends']:
            print(f"Trend Data Points:          {len(data['trends'].get('data', []))}")
        print("[OK] Report retrieved successfully")
        return True
    else:
        print(f"[FAIL] Status: {response.status_code}")
        return False

def main():
    """Run all tests"""
    print_header("DASHBOARD API COMPREHENSIVE TEST")
    
    # Setup test data
    user_id = setup_test_data()
    if not user_id:
        print("\nFailed to create test user. Aborting.")
        return False
    
    # Run all tests
    tests = [
        ("Quick Stats", lambda: test_quick_stats(user_id)),
        ("Summary", lambda: test_summary(user_id)),
        ("Health Indicators", lambda: test_health_indicators(user_id)),
        ("Categories", lambda: test_categories(user_id)),
        ("Recent Transactions", lambda: test_recent_transactions(user_id)),
        ("Trends", lambda: test_trends(user_id)),
        ("Spending Patterns", lambda: test_spending_patterns(user_id)),
        ("Overview", lambda: test_overview(user_id)),
        ("Comparison", lambda: test_comparison(user_id)),
        ("Detailed Report", lambda: test_report(user_id)),
    ]
    
    results = {}
    for test_name, test_func in tests:
        try:
            results[test_name] = test_func()
        except Exception as e:
            print(f"[ERROR] {test_name}: {str(e)}")
            results[test_name] = False
    
    # Print summary
    print_header("TEST SUMMARY")
    passed = sum(1 for v in results.values() if v)
    total = len(results)
    
    print(f"\nTests Passed: {passed}/{total}")
    for test_name, result in results.items():
        status = "[OK]" if result else "[FAIL]"
        print(f"  {status} {test_name}")
    
    print("\n" + "=" * 80)
    if passed == total:
        print("ALL TESTS PASSED")
    else:
        print(f"SOME TESTS FAILED ({total - passed} failures)")
    print("=" * 80)
    
    return passed == total

if __name__ == "__main__":
    success = main()
    sys.exit(0 if success else 1)
