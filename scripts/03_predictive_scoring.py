"""
03_predictive_scoring.py
========================
Predictive Churn Scoring — Bonus Module

Two approaches:
  A) Rule-based ChurnRisk score (already in cleaned CSV — from script 02)
  B) Logistic Regression (scikit-learn) — trains a model, reports metrics,
     and appends a LogisticChurnProb column to cleaned dataset.

Output:
  - Prints model metrics (Accuracy, Precision, Recall, AUC-ROC)
  - Saves updated CSV with LogisticChurnProb at data/cleaned_telco_churn.csv
"""

import os
import sys
import numpy as np
import pandas as pd

# ── Paths ─────────────────────────────────────────────────────────────────────
SCRIPT_DIR  = os.path.dirname(os.path.abspath(__file__))
PROJECT_DIR = os.path.dirname(SCRIPT_DIR)
DATA_DIR    = os.path.join(PROJECT_DIR, "data")
CLEANED_PATH = os.path.join(DATA_DIR, "cleaned_telco_churn.csv")

print("=" * 60)
print("Predictive Churn Scoring (Logistic Regression)")
print("=" * 60)

# ── Try to import sklearn; fall back to rule-based only ──────────────────────
try:
    from sklearn.linear_model import LogisticRegression
    from sklearn.model_selection import train_test_split
    from sklearn.preprocessing import LabelEncoder, StandardScaler
    from sklearn.metrics import (accuracy_score, precision_score,
                                  recall_score, roc_auc_score,
                                  confusion_matrix, classification_report)
    SKLEARN_AVAILABLE = True
except ImportError:
    SKLEARN_AVAILABLE = False
    print("⚠  scikit-learn not installed. Only rule-based scores available.")
    print("   Run: pip install scikit-learn")

# ── Load data ─────────────────────────────────────────────────────────────────
df = pd.read_csv(CLEANED_PATH)
print(f"\nLoaded: {len(df):,} rows, {df.shape[1]} columns")

if not SKLEARN_AVAILABLE:
    print("\n📊 Rule-based ChurnRisk summary:")
    print(df["ChurnRisk"].describe())
    sys.exit(0)

# ── Feature selection ─────────────────────────────────────────────────────────
CATEGORICAL_FEATURES = [
    "Gender", "SeniorCitizen", "Partner", "Dependents",
    "PhoneService", "MultipleLines", "InternetService",
    "OnlineSecurity", "OnlineBackup", "DeviceProtection",
    "TechSupport", "StreamingTV", "StreamingMovies",
    "Contract", "PaperlessBilling", "PaymentMethod",
    "TenureGroup", "RevenueSegment", "AgeGroup", "RiskCategory",
]
NUMERIC_FEATURES = ["Tenure", "MonthlyCharges", "TotalCharges", "ChurnRisk"]
TARGET = "ChurnBinary"

# Filter to available columns
all_features = [c for c in CATEGORICAL_FEATURES + NUMERIC_FEATURES if c in df.columns]
X_raw = df[all_features].copy()
y     = df[TARGET].copy()

print(f"\nFeatures used: {len(all_features)}")
print(f"Target:        {TARGET} (0=retained, 1=churned)")

# ── Encode categoricals ───────────────────────────────────────────────────────
encoders = {}
for col in CATEGORICAL_FEATURES:
    if col in X_raw.columns:
        le = LabelEncoder()
        X_raw[col] = le.fit_transform(X_raw[col].astype(str))
        encoders[col] = le

# ── Scale numerics ────────────────────────────────────────────────────────────
scaler = StandardScaler()
X_scaled = scaler.fit_transform(X_raw)

# ── Train/test split ──────────────────────────────────────────────────────────
X_train, X_test, y_train, y_test = train_test_split(
    X_scaled, y, test_size=0.20, random_state=42, stratify=y
)

print(f"\nTrain size: {len(X_train):,}  |  Test size: {len(X_test):,}")

# ── Train Logistic Regression ─────────────────────────────────────────────────
model = LogisticRegression(max_iter=1000, random_state=42, C=1.0)
model.fit(X_train, y_train)

# ── Evaluate ──────────────────────────────────────────────────────────────────
y_pred      = model.predict(X_test)
y_prob      = model.predict_proba(X_test)[:, 1]

accuracy    = accuracy_score(y_test, y_pred)
precision   = precision_score(y_test, y_pred)
recall      = recall_score(y_test, y_pred)
auc         = roc_auc_score(y_test, y_prob)
cm          = confusion_matrix(y_test, y_pred)

print("\n" + "─" * 40)
print("📈  MODEL EVALUATION METRICS")
print("─" * 40)
print(f"   Accuracy:          {accuracy:.4f} ({accuracy*100:.2f}%)")
print(f"   Precision:         {precision:.4f}")
print(f"   Recall:            {recall:.4f}")
print(f"   ROC-AUC Score:     {auc:.4f}")
print("\n   Confusion Matrix:")
print(f"     True Neg:  {cm[0][0]:>6,}  │  False Pos: {cm[0][1]:>6,}")
print(f"     False Neg: {cm[1][0]:>6,}  │  True Pos:  {cm[1][1]:>6,}")
print("\n" + classification_report(y_test, y_pred, target_names=["Retained","Churned"]))

# ── Feature importances (coefficients) ───────────────────────────────────────
print("─" * 40)
print("🔑  TOP 10 CHURN PREDICTORS (by coefficient magnitude):")
feature_names = all_features
coefs = pd.Series(np.abs(model.coef_[0]), index=feature_names).sort_values(ascending=False)
for rank, (feat, coef) in enumerate(coefs.head(10).items(), 1):
    sign = "↑" if model.coef_[0][feature_names.index(feat)] > 0 else "↓"
    print(f"   {rank:>2}. {feat:<30} {sign}  {coef:.4f}")

# ── Append predictions to full dataset ───────────────────────────────────────
print("\n─" * 40)
print("Appending LogisticChurnProb to cleaned dataset...")
X_full_scaled = scaler.transform(X_raw)
df["LogisticChurnProb"] = (model.predict_proba(X_full_scaled)[:, 1] * 100).round(1)

# Combined final risk: weight rule-based + logistic
df["FinalChurnScore"] = (0.4 * df["ChurnRisk"] + 0.6 * df["LogisticChurnProb"]).round(1)

df.to_csv(CLEANED_PATH, index=False)
print(f"✅  Updated dataset saved: {CLEANED_PATH}")

# Summary by risk category
print("\n📊  CHURN SCORE SUMMARY BY RISK CATEGORY:")
summary = df.groupby("RiskCategory").agg(
    Customers=("CustomerID", "count"),
    AvgChurnScore=("FinalChurnScore", "mean"),
    ActualChurnRate=("ChurnBinary", "mean")
).round(3)
summary["ActualChurnRate"] = (summary["ActualChurnRate"] * 100).round(1).astype(str) + "%"
print(summary.to_string())
print("=" * 60)
