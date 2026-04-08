-- =============================================================================
-- Customer Churn Intelligence & Retention Dashboard
-- SQL Analysis Queries
-- Database: SQLite-compatible (also works on PostgreSQL / MySQL with minor edits)
-- Dataset: cleaned_telco_churn.csv (loaded as table: customers)
-- =============================================================================

-- ─────────────────────────────────────────────────────────────────────────────
-- QUERY 1: Overall Churn Rate
-- Business Question: What percentage of customers churned?
-- ─────────────────────────────────────────────────────────────────────────────
SELECT
    COUNT(*)                                        AS total_customers,
    SUM(ChurnBinary)                                AS total_churned,
    COUNT(*) - SUM(ChurnBinary)                     AS total_retained,
    ROUND(SUM(ChurnBinary) * 100.0 / COUNT(*), 2)  AS churn_rate_pct,
    ROUND((COUNT(*) - SUM(ChurnBinary)) * 100.0 / COUNT(*), 2) AS retention_rate_pct
FROM customers;


-- ─────────────────────────────────────────────────────────────────────────────
-- QUERY 2: Churn Rate by Contract Type
-- Business Question: Which contract types have the highest churn?
-- ─────────────────────────────────────────────────────────────────────────────
SELECT
    Contract,
    COUNT(*)                                        AS total_customers,
    SUM(ChurnBinary)                                AS churned_customers,
    ROUND(SUM(ChurnBinary) * 100.0 / COUNT(*), 2)  AS churn_rate_pct,
    ROUND(AVG(MonthlyCharges), 2)                   AS avg_monthly_charges
FROM customers
GROUP BY Contract
ORDER BY churn_rate_pct DESC;


-- ─────────────────────────────────────────────────────────────────────────────
-- QUERY 3: Churn Rate by Age Group and Region
-- Business Question: What is the churn rate by age group and region?
-- ─────────────────────────────────────────────────────────────────────────────
SELECT
    AgeGroup,
    Region,
    COUNT(*)                                        AS total_customers,
    SUM(ChurnBinary)                                AS churned,
    ROUND(SUM(ChurnBinary) * 100.0 / COUNT(*), 2)  AS churn_rate_pct
FROM customers
GROUP BY AgeGroup, Region
ORDER BY AgeGroup, churn_rate_pct DESC;

-- Rollup summary by Age Group only
SELECT
    AgeGroup,
    COUNT(*)                                        AS total_customers,
    SUM(ChurnBinary)                                AS churned,
    ROUND(SUM(ChurnBinary) * 100.0 / COUNT(*), 2)  AS churn_rate_pct,
    ROUND(AVG(MonthlyCharges), 2)                   AS avg_monthly_charges
FROM customers
GROUP BY AgeGroup
ORDER BY churn_rate_pct DESC;


-- ─────────────────────────────────────────────────────────────────────────────
-- QUERY 4: Top 10 High-Value Customers Who Churned
-- Business Question: Who are the highest-revenue customers we lost?
-- ─────────────────────────────────────────────────────────────────────────────
SELECT
    CustomerID,
    AgeGroup,
    Region,
    Contract,
    Tenure,
    MonthlyCharges,
    ROUND(TotalCharges, 2)  AS TotalCharges,
    PaymentMethod,
    InternetService,
    ChurnRisk
FROM customers
WHERE Churn = 'Yes'
ORDER BY TotalCharges DESC
LIMIT 10;


-- ─────────────────────────────────────────────────────────────────────────────
-- QUERY 5: Monthly Revenue Lost Due to Churn
-- Business Question: How much monthly revenue is lost because of churned customers?
-- ─────────────────────────────────────────────────────────────────────────────
SELECT
    ROUND(SUM(MonthlyCharges), 2)                   AS monthly_revenue_lost,
    ROUND(SUM(TotalCharges), 2)                     AS total_revenue_lost,
    COUNT(*)                                        AS churned_customers,
    ROUND(AVG(MonthlyCharges), 2)                   AS avg_monthly_charges_lost
FROM customers
WHERE Churn = 'Yes';

-- Revenue lost by contract type
SELECT
    Contract,
    COUNT(*)                                        AS churned_customers,
    ROUND(SUM(MonthlyCharges), 2)                   AS monthly_revenue_lost,
    ROUND(SUM(TotalCharges), 2)                     AS total_revenue_lost
FROM customers
WHERE Churn = 'Yes'
GROUP BY Contract
ORDER BY monthly_revenue_lost DESC;


-- ─────────────────────────────────────────────────────────────────────────────
-- QUERY 6: Churn Rate by Payment Method
-- Business Question: Does payment method correlate with churn?
-- ─────────────────────────────────────────────────────────────────────────────
SELECT
    PaymentMethod,
    COUNT(*)                                        AS total_customers,
    SUM(ChurnBinary)                                AS churned,
    ROUND(SUM(ChurnBinary) * 100.0 / COUNT(*), 2)  AS churn_rate_pct,
    ROUND(AVG(MonthlyCharges), 2)                   AS avg_monthly_charges
FROM customers
GROUP BY PaymentMethod
ORDER BY churn_rate_pct DESC;


-- ─────────────────────────────────────────────────────────────────────────────
-- QUERY 7: Average Tenure — Churned vs Retained
-- Business Question: How long do churned customers stay vs. loyal ones?
-- ─────────────────────────────────────────────────────────────────────────────
SELECT
    Churn,
    COUNT(*)                    AS customers,
    ROUND(AVG(Tenure), 1)       AS avg_tenure_months,
    ROUND(MIN(Tenure), 0)       AS min_tenure,
    ROUND(MAX(Tenure), 0)       AS max_tenure,
    ROUND(AVG(MonthlyCharges), 2) AS avg_monthly_charges,
    ROUND(AVG(TotalCharges), 2) AS avg_total_charges
FROM customers
GROUP BY Churn;


-- ─────────────────────────────────────────────────────────────────────────────
-- QUERY 8: Churn by Internet Service Type
-- Business Question: Which internet service type is most at risk?
-- ─────────────────────────────────────────────────────────────────────────────
SELECT
    InternetService,
    COUNT(*)                                        AS total_customers,
    SUM(ChurnBinary)                                AS churned,
    ROUND(SUM(ChurnBinary) * 100.0 / COUNT(*), 2)  AS churn_rate_pct,
    ROUND(AVG(MonthlyCharges), 2)                   AS avg_monthly_charges
FROM customers
GROUP BY InternetService
ORDER BY churn_rate_pct DESC;


-- ─────────────────────────────────────────────────────────────────────────────
-- QUERY 9: Customer Segmentation — High Risk vs Low Risk
-- Business Question: How many customers are at high risk of churning?
-- ─────────────────────────────────────────────────────────────────────────────
SELECT
    RiskCategory,
    COUNT(*)                                        AS customers,
    SUM(ChurnBinary)                                AS actual_churned,
    ROUND(SUM(ChurnBinary) * 100.0 / COUNT(*), 2)  AS actual_churn_rate_pct,
    ROUND(AVG(MonthlyCharges), 2)                   AS avg_monthly_charges,
    ROUND(SUM(MonthlyCharges), 2)                   AS total_monthly_revenue
FROM customers
GROUP BY RiskCategory
ORDER BY
    CASE RiskCategory
        WHEN 'High Risk'   THEN 1
        WHEN 'Medium Risk' THEN 2
        WHEN 'Low Risk'    THEN 3
    END;


-- ─────────────────────────────────────────────────────────────────────────────
-- QUERY 10: Retention Opportunity — High Risk Customers NOT Yet Churned
-- Business Question: Which high-risk customers can we still save?
-- ─────────────────────────────────────────────────────────────────────────────
SELECT
    CustomerID,
    AgeGroup,
    Region,
    Contract,
    Tenure,
    MonthlyCharges,
    ChurnRisk,
    RiskCategory,
    InternetService,
    PaymentMethod
FROM customers
WHERE Churn = 'No'
  AND RiskCategory = 'High Risk'
ORDER BY ChurnRisk DESC, MonthlyCharges DESC
LIMIT 20;
