"""
04_run_sql_analysis.py
======================
Runs all SQL business queries against the cleaned dataset using SQLite.
Prints formatted results for each query to console.
"""

import os
import sys
import sqlite3
import pandas as pd

SCRIPT_DIR  = os.path.dirname(os.path.abspath(__file__))
PROJECT_DIR = os.path.dirname(SCRIPT_DIR)
DATA_DIR    = os.path.join(PROJECT_DIR, "data")
SQL_DIR     = os.path.join(PROJECT_DIR, "sql")
CLEANED_PATH = os.path.join(DATA_DIR, "cleaned_telco_churn.csv")

print("=" * 70)
print("Customer Churn — SQL Analysis Runner")
print("=" * 70)

# ── Load CSV into SQLite in-memory DB ─────────────────────────────────────────
df = pd.read_csv(CLEANED_PATH)
conn = sqlite3.connect(":memory:")
df.to_sql("customers", conn, if_exists="replace", index=False)
print(f"\n✅  Loaded {len(df):,} rows into SQLite (in-memory)")

def run_query(title, sql):
    print(f"\n{'─'*70}")
    print(f"📊  {title}")
    print(f"{'─'*70}")
    try:
        result = pd.read_sql_query(sql, conn)
        print(result.to_string(index=False))
    except Exception as e:
        print(f"❌  Error: {e}")
    return result

# ── Q1: Overall Churn Rate ────────────────────────────────────────────────────
run_query("Overall Churn Rate", """
    SELECT
        COUNT(*)                                        AS total_customers,
        SUM(ChurnBinary)                                AS total_churned,
        COUNT(*) - SUM(ChurnBinary)                     AS total_retained,
        ROUND(SUM(ChurnBinary) * 100.0 / COUNT(*), 2)  AS churn_rate_pct,
        ROUND((COUNT(*) - SUM(ChurnBinary)) * 100.0 / COUNT(*), 2) AS retention_rate_pct
    FROM customers
""")

# ── Q2: Churn by Contract Type ────────────────────────────────────────────────
run_query("Churn Rate by Contract Type", """
    SELECT Contract,
        COUNT(*) AS total_customers,
        SUM(ChurnBinary) AS churned_customers,
        ROUND(SUM(ChurnBinary)*100.0/COUNT(*),2) AS churn_rate_pct,
        ROUND(AVG(MonthlyCharges),2) AS avg_monthly_charges
    FROM customers GROUP BY Contract ORDER BY churn_rate_pct DESC
""")

# ── Q3: Churn by Age Group and Region ────────────────────────────────────────
run_query("Churn Rate by Age Group", """
    SELECT AgeGroup,
        COUNT(*) AS total_customers,
        SUM(ChurnBinary) AS churned,
        ROUND(SUM(ChurnBinary)*100.0/COUNT(*),2) AS churn_rate_pct,
        ROUND(AVG(MonthlyCharges),2) AS avg_monthly_charges
    FROM customers GROUP BY AgeGroup ORDER BY churn_rate_pct DESC
""")

run_query("Churn Rate by Age Group & Region (Top 15)", """
    SELECT AgeGroup, Region,
        COUNT(*) AS total,
        SUM(ChurnBinary) AS churned,
        ROUND(SUM(ChurnBinary)*100.0/COUNT(*),2) AS churn_rate_pct
    FROM customers
    GROUP BY AgeGroup, Region
    ORDER BY churn_rate_pct DESC LIMIT 15
""")

# ── Q4: Top 10 High-Value Churned Customers ──────────────────────────────────
run_query("Top 10 High-Value Churned Customers", """
    SELECT CustomerID, AgeGroup, Region, Contract, Tenure,
        MonthlyCharges, ROUND(TotalCharges,2) AS TotalCharges, ChurnRisk
    FROM customers WHERE Churn='Yes'
    ORDER BY TotalCharges DESC LIMIT 10
""")

# ── Q5: Revenue Lost ──────────────────────────────────────────────────────────
run_query("Monthly Revenue Lost Due to Churn", """
    SELECT
        ROUND(SUM(MonthlyCharges),2) AS monthly_revenue_lost,
        ROUND(SUM(TotalCharges),2)   AS total_revenue_lost,
        COUNT(*)                     AS churned_customers,
        ROUND(AVG(MonthlyCharges),2) AS avg_monthly_charges_lost
    FROM customers WHERE Churn='Yes'
""")

run_query("Revenue Lost by Contract Type", """
    SELECT Contract, COUNT(*) AS churned,
        ROUND(SUM(MonthlyCharges),2) AS monthly_revenue_lost,
        ROUND(SUM(TotalCharges),2)   AS total_revenue_lost
    FROM customers WHERE Churn='Yes'
    GROUP BY Contract ORDER BY monthly_revenue_lost DESC
""")

# ── Q6: Churn by Payment Method ──────────────────────────────────────────────
run_query("Churn Rate by Payment Method", """
    SELECT PaymentMethod,
        COUNT(*) AS total,
        SUM(ChurnBinary) AS churned,
        ROUND(SUM(ChurnBinary)*100.0/COUNT(*),2) AS churn_rate_pct
    FROM customers GROUP BY PaymentMethod ORDER BY churn_rate_pct DESC
""")

# ── Q7: Avg Tenure Churned vs Retained ───────────────────────────────────────
run_query("Average Tenure — Churned vs Retained", """
    SELECT Churn, COUNT(*) AS customers,
        ROUND(AVG(Tenure),1) AS avg_tenure_months,
        ROUND(AVG(MonthlyCharges),2) AS avg_monthly_charges,
        ROUND(AVG(TotalCharges),2) AS avg_total_charges
    FROM customers GROUP BY Churn
""")

# ── Q8: Churn by Internet Service ────────────────────────────────────────────
run_query("Churn Rate by Internet Service", """
    SELECT InternetService,
        COUNT(*) AS total,
        SUM(ChurnBinary) AS churned,
        ROUND(SUM(ChurnBinary)*100.0/COUNT(*),2) AS churn_rate_pct
    FROM customers GROUP BY InternetService ORDER BY churn_rate_pct DESC
""")

# ── Q9: Risk Segmentation ─────────────────────────────────────────────────────
run_query("Customer Risk Segmentation", """
    SELECT RiskCategory,
        COUNT(*) AS customers,
        SUM(ChurnBinary) AS actual_churned,
        ROUND(SUM(ChurnBinary)*100.0/COUNT(*),2) AS actual_churn_rate_pct,
        ROUND(AVG(MonthlyCharges),2) AS avg_monthly_charges,
        ROUND(SUM(MonthlyCharges),2) AS total_monthly_revenue
    FROM customers GROUP BY RiskCategory
    ORDER BY CASE RiskCategory WHEN 'High Risk' THEN 1 WHEN 'Medium Risk' THEN 2 ELSE 3 END
""")

conn.close()
print(f"\n{'='*70}")
print("✅  All SQL queries executed successfully.")
print("=" * 70)
