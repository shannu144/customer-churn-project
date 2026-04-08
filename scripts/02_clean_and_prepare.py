"""
02_clean_and_prepare.py
=======================
Data Cleaning & Feature Engineering for Telco Customer Churn Dataset.

Steps:
  1. Load raw dataset
  2. Drop duplicate CustomerIDs
  3. Fix TotalCharges (blank → compute from Tenure × MonthlyCharges)
  4. Convert data types
  5. Engineer calculated columns: TenureGroup, RevenueSegment, AgeGroup, ChurnRisk
  6. Save cleaned dataset

Output: data/cleaned_telco_churn.csv
"""

import os
import sys
import numpy as np
import pandas as pd

SCRIPT_DIR  = os.path.dirname(os.path.abspath(__file__))
PROJECT_DIR = os.path.dirname(SCRIPT_DIR)
DATA_DIR    = os.path.join(PROJECT_DIR, "data")

RAW_PATH     = os.path.join(DATA_DIR, "raw_telco_churn.csv")
CLEANED_PATH = os.path.join(DATA_DIR, "cleaned_telco_churn.csv")

# ── 1. Load ───────────────────────────────────────────────────────────────────
print("=" * 60)
print("Step 1: Loading raw dataset")
df = pd.read_csv(RAW_PATH)
print(f"   Rows loaded:   {len(df):,}")
print(f"   Columns:       {df.shape[1]}")

# ── 2. Remove duplicate CustomerIDs ──────────────────────────────────────────
print("\nStep 2: Removing duplicates")
before = len(df)
df = df.drop_duplicates(subset=["CustomerID"], keep="first")
after  = len(df)
print(f"   Duplicates removed: {before - after:,} → {after:,} unique customers")

# ── 3. Fix TotalCharges ───────────────────────────────────────────────────────
print("\nStep 3: Fixing TotalCharges (blank values → Tenure × MonthlyCharges)")
df["TotalCharges"] = df["TotalCharges"].replace("", np.nan)
df["TotalCharges"] = pd.to_numeric(df["TotalCharges"], errors="coerce")
blank_mask = df["TotalCharges"].isna()
df.loc[blank_mask, "TotalCharges"] = (
    df.loc[blank_mask, "Tenure"] * df.loc[blank_mask, "MonthlyCharges"]
).round(2)
print(f"   Imputed blanks:     {blank_mask.sum():,}")
print(f"   Remaining nulls:    {df['TotalCharges'].isna().sum()}")

# ── 4. Type conversions ───────────────────────────────────────────────────────
print("\nStep 4: Converting data types")
df["SeniorCitizen"] = df["SeniorCitizen"].map({0: "No", 1: "Yes"})
df["ChurnBinary"]   = (df["Churn"] == "Yes").astype(int)
df["MonthlyCharges"] = pd.to_numeric(df["MonthlyCharges"], errors="coerce")
print("   SeniorCitizen → Yes/No label")
print("   ChurnBinary   → 0 / 1 integer")
print("   MonthlyCharges → float")

# ── 5. Feature engineering ────────────────────────────────────────────────────
print("\nStep 5: Feature engineering")

# 5a. TenureGroup
def tenure_group(t):
    if t <= 12:
        return "New (0-12m)"
    elif t <= 24:
        return "Growing (13-24m)"
    elif t <= 48:
        return "Loyal (25-48m)"
    else:
        return "Champion (49m+)"

df["TenureGroup"] = df["Tenure"].apply(tenure_group)
print(f"   TenureGroup distribution:\n{df['TenureGroup'].value_counts().to_string()}")

# 5b. RevenueSegment
def revenue_segment(mc):
    if mc < 40:
        return "Low (<$40)"
    elif mc < 70:
        return "Mid ($40-$70)"
    else:
        return "High (>$70)"

df["RevenueSegment"] = df["MonthlyCharges"].apply(revenue_segment)
print(f"\n   RevenueSegment distribution:\n{df['RevenueSegment'].value_counts().to_string()}")

# 5c. AgeGroup (recalculate cleanly from Age column)
if "Age" in df.columns:
    def age_group(a):
        if a < 30:
            return "Young (18-29)"
        elif a < 50:
            return "Middle (30-49)"
        else:
            return "Senior (50+)"
    df["AgeGroup"] = df["Age"].apply(age_group)
    print(f"\n   AgeGroup distribution:\n{df['AgeGroup'].value_counts().to_string()}")

# 5d. Rule-based ChurnRisk score (0–100)
def churn_risk_score(row):
    score = 10  # baseline

    # Contract type
    if row["Contract"] == "Month-to-month":
        score += 35
    elif row["Contract"] == "One year":
        score += 15

    # Tenure
    if row["Tenure"] < 6:
        score += 25
    elif row["Tenure"] < 12:
        score += 15
    elif row["Tenure"] < 24:
        score += 8
    elif row["Tenure"] > 48:
        score -= 10

    # Monthly charges
    if row["MonthlyCharges"] > 75:
        score += 12
    elif row["MonthlyCharges"] > 65:
        score += 6
    elif row["MonthlyCharges"] < 30:
        score -= 5

    # Internet service
    if row["InternetService"] == "Fiber optic":
        score += 8

    # Payment method
    if row["PaymentMethod"] == "Electronic check":
        score += 8

    # Senior citizen
    if row["SeniorCitizen"] == "Yes":
        score += 5

    # No tech support / online security
    if row.get("TechSupport") == "No":
        score += 4
    if row.get("OnlineSecurity") == "No":
        score += 3

    return min(max(score, 0), 100)

df["ChurnRisk"] = df.apply(churn_risk_score, axis=1)
print(f"\n   ChurnRisk (0-100): mean={df['ChurnRisk'].mean():.1f}, "
      f"max={df['ChurnRisk'].max()}, min={df['ChurnRisk'].min()}")

# 5e. RiskCategory
def risk_category(r):
    if r >= 70:
        return "High Risk"
    elif r >= 45:
        return "Medium Risk"
    else:
        return "Low Risk"

df["RiskCategory"] = df["ChurnRisk"].apply(risk_category)
print(f"\n   RiskCategory distribution:\n{df['RiskCategory'].value_counts().to_string()}")

# ── 6. Final validation ───────────────────────────────────────────────────────
print("\nStep 6: Final validation")
print(f"   Total rows:         {len(df):,}")
print(f"   Total columns:      {df.shape[1]}")
print(f"   Null values:\n{df.isnull().sum()[df.isnull().sum() > 0]}")
churn_rate = df["ChurnBinary"].mean() * 100
print(f"\n   Overall Churn Rate: {churn_rate:.1f}%")
print(f"   Churned:            {df['ChurnBinary'].sum():,}")
print(f"   Retained:           {(df['ChurnBinary'] == 0).sum():,}")

# ── 7. Save ───────────────────────────────────────────────────────────────────
df.to_csv(CLEANED_PATH, index=False)
print(f"\n✅  Cleaned dataset saved: {CLEANED_PATH}")
print("=" * 60)
