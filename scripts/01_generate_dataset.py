"""
01_generate_dataset.py
======================
Generates a realistic 7,043-row synthetic Telco Customer Churn dataset
matching IBM Telco Churn schema with additional Region & Age columns.
Churn probability is weighted by contract type, tenure, and monthly charges.
Output: data/raw_telco_churn.csv
"""

import numpy as np
import pandas as pd
import random
import os
import sys

np.random.seed(42)
random.seed(42)

N = 7043

# ── Output path ──────────────────────────────────────────────────────────────
SCRIPT_DIR = os.path.dirname(os.path.abspath(__file__))
PROJECT_DIR = os.path.dirname(SCRIPT_DIR)
DATA_DIR = os.path.join(PROJECT_DIR, "data")
os.makedirs(DATA_DIR, exist_ok=True)
OUTPUT_PATH = os.path.join(DATA_DIR, "raw_telco_churn.csv")

# ── Categorical options ───────────────────────────────────────────────────────
GENDERS        = ["Male", "Female"]
YES_NO         = ["Yes", "No"]
CONTRACTS      = ["Month-to-month", "One year", "Two year"]
PAYMENT_METHS  = ["Electronic check", "Mailed check",
                   "Bank transfer (automatic)", "Credit card (automatic)"]
INTERNET_SVCS  = ["DSL", "Fiber optic", "No"]
REGIONS        = ["North", "South", "East", "West", "Central"]
AGE_GROUPS     = ["Young (18-29)", "Middle (30-49)", "Senior (50+)"]

# ── Helper generators ─────────────────────────────────────────────────────────
def make_customer_ids(n):
    return [f"CUST-{str(i).zfill(6)}" for i in range(1, n + 1)]

def make_tenure():
    """Bimodal: many new + many long-term. Generates N+100 items to safely slice."""
    extra = N + 100
    new_customers  = np.random.randint(0, 12,  size=int(extra * 0.35) + 1)
    mid_customers  = np.random.randint(12, 36, size=int(extra * 0.25) + 1)
    long_customers = np.random.randint(36, 73, size=int(extra * 0.45) + 1)
    all_t = np.concatenate([new_customers, mid_customers, long_customers])
    np.random.shuffle(all_t)
    return all_t[:N].tolist()

def make_monthly_charges(internet_service, contract):
    base = {"No": 20, "DSL": 45, "Fiber optic": 70}
    b = base[internet_service]
    addon = np.random.uniform(-5, 25)
    if contract == "Two year":
        addon -= 8
    elif contract == "One year":
        addon -= 4
    return max(18.0, round(b + addon, 2))

def make_total_charges(tenure, monthly_charges):
    if tenure == 0:
        return ""          # intentional blank — cleaned later
    noise = np.random.uniform(-10, 10)
    return round(tenure * monthly_charges + noise, 2)

def make_age(age_group):
    if age_group == "Young (18-29)":
        return random.randint(18, 29)
    elif age_group == "Middle (30-49)":
        return random.randint(30, 49)
    else:
        return random.randint(50, 80)

def churn_probability(contract, tenure, monthly_charges, internet_service,
                       payment_method, senior):
    """Calibrated to produce ~26% overall churn rate."""
    p = 0.10  # base

    # Contract type — strongest predictor
    if contract == "Month-to-month":
        p += 0.28
    elif contract == "One year":
        p += 0.08

    # Tenure — new customers churn more
    if tenure < 6:
        p += 0.18
    elif tenure < 12:
        p += 0.10
    elif tenure < 24:
        p += 0.04
    elif tenure > 48:
        p -= 0.06

    # High monthly charges drive dissatisfaction
    if monthly_charges > 75:
        p += 0.10
    elif monthly_charges > 65:
        p += 0.05
    elif monthly_charges < 30:
        p -= 0.05

    # Fiber optic — higher churn (competitive market)
    if internet_service == "Fiber optic":
        p += 0.07

    # Electronic check — less engagement, more churn
    if payment_method == "Electronic check":
        p += 0.06

    # Senior citizens churn slightly more
    if senior == 1:
        p += 0.04

    return min(max(p, 0.01), 0.99)

# ── Build records ─────────────────────────────────────────────────────────────
print("Generating dataset...")

customer_ids   = make_customer_ids(N)
genders        = np.random.choice(GENDERS, N, p=[0.50, 0.50]).tolist()
senior_cits    = np.random.choice([0, 1], N, p=[0.84, 0.16]).tolist()
partners       = np.random.choice(YES_NO, N, p=[0.48, 0.52]).tolist()
dependents     = np.random.choice(YES_NO, N, p=[0.30, 0.70]).tolist()
contracts      = np.random.choice(CONTRACTS, N, p=[0.55, 0.24, 0.21]).tolist()
payment_meths  = np.random.choice(PAYMENT_METHS, N,
                                   p=[0.34, 0.23, 0.22, 0.21]).tolist()
paperless      = np.random.choice(YES_NO, N, p=[0.59, 0.41]).tolist()
internet_svcs  = np.random.choice(INTERNET_SVCS, N, p=[0.34, 0.44, 0.22]).tolist()
phone_svcs     = np.random.choice(YES_NO, N, p=[0.90, 0.10]).tolist()
regions        = np.random.choice(REGIONS, N,
                                   p=[0.22, 0.20, 0.20, 0.20, 0.18]).tolist()
age_groups_raw = np.random.choice(AGE_GROUPS, N,
                                   p=[0.25, 0.50, 0.25]).tolist()

tenures = make_tenure()

rows = []
for i in range(N):
    contract       = contracts[i]
    internet       = internet_svcs[i]
    payment        = payment_meths[i]
    senior         = senior_cits[i]
    tenure         = tenures[i]
    age_grp        = age_groups_raw[i]
    monthly_chg    = make_monthly_charges(internet, contract)
    total_chg      = make_total_charges(tenure, monthly_chg)

    # Internet-dependent services
    if internet == "No":
        online_sec = online_bak = dev_prot = tech_sup = stream_tv = stream_mv = "No internet service"
    else:
        online_sec = random.choice(YES_NO)
        online_bak = random.choice(YES_NO)
        dev_prot   = random.choice(YES_NO)
        tech_sup   = random.choice(YES_NO)
        stream_tv  = random.choice(YES_NO)
        stream_mv  = random.choice(YES_NO)

    # Phone-dependent services
    if phone_svcs[i] == "No":
        multi_lines = "No phone service"
    else:
        multi_lines = random.choice(YES_NO)

    # Churn
    p_churn = churn_probability(contract, tenure, monthly_chg, internet, payment, senior)
    churn   = "Yes" if np.random.random() < p_churn else "No"

    rows.append({
        "CustomerID":       customer_ids[i],
        "Gender":           genders[i],
        "SeniorCitizen":    senior,
        "Partner":          partners[i],
        "Dependents":       dependents[i],
        "Age":              make_age(age_grp),
        "AgeGroup":         age_grp,
        "Region":           regions[i],
        "Tenure":           tenure,
        "PhoneService":     phone_svcs[i],
        "MultipleLines":    multi_lines,
        "InternetService":  internet,
        "OnlineSecurity":   online_sec,
        "OnlineBackup":     online_bak,
        "DeviceProtection": dev_prot,
        "TechSupport":      tech_sup,
        "StreamingTV":      stream_tv,
        "StreamingMovies":  stream_mv,
        "Contract":         contract,
        "PaperlessBilling": paperless[i],
        "PaymentMethod":    payment,
        "MonthlyCharges":   monthly_chg,
        "TotalCharges":     total_chg,
        "Churn":            churn,
    })

df = pd.DataFrame(rows)

# ── Introduce 2-3% duplicates (real-world noise, will be removed in cleaning) ─
n_dupes = int(N * 0.025)
dupe_rows = df.sample(n_dupes, random_state=7).copy()
df = pd.concat([df, dupe_rows], ignore_index=True)

df.to_csv(OUTPUT_PATH, index=False)

total     = len(df)
churned   = (df["Churn"] == "Yes").sum()
churn_pct = churned / total * 100

print(f"✅  Dataset saved: {OUTPUT_PATH}")
print(f"   Total rows (incl. dupes): {total:,}")
print(f"   Churned customers:        {churned:,} ({churn_pct:.1f}%)")
print(f"   Blank TotalCharges:       {(df['TotalCharges'] == '').sum():,}")
print(f"   Columns: {list(df.columns)}")
