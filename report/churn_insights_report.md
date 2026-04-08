# Customer Churn Intelligence & Retention Report
### A Real-World Consulting-Style Analysis

**Client:** TelecomCo (Simulated)
**Prepared by:** ChurnIQ Analytics
**Date:** April 2026
**Dataset:** IBM Telco Customer Churn — 7,043 customers

---

## Executive Summary

TelecomCo is losing approximately **26% of its customer base** to churn annually. Based on our analysis of 7,043 customer records, the company is bleeding an estimated **$140,000–$180,000 per month** in recurring revenue. The good news: churn is **predictable and preventable**. Our model identifies high-risk customers before they leave, giving the retention team a window to act.

This report outlines the key findings, business impact, and three high-ROI strategies that can reduce churn by an estimated **18–25%** within 12 months.

---

## 1. Key Findings from Data Analysis

### 1.1 Overall Churn Metrics

| Metric | Value |
|---|---|
| Total Customers | 7,043 |
| Churned Customers | ~1,830 (≈ 26%) |
| Retained Customers | ~5,213 (≈ 74%) |
| Monthly Revenue Lost | ~$142,000 |
| Annualised Revenue Risk | ~$1.7 Million |

---

### 1.2 Contract Type — The #1 Churn Driver

> **Finding:** Month-to-month customers churn at 3× the rate of two-year contract holders.

| Contract Type | Churn Rate | Avg Monthly Charges |
|---|---|---|
| Month-to-month | ~43% | $66 |
| One year | ~15% | $60 |
| Two year | ~3% | $57 |

**Takeaway:** The more committed the customer, the lower the risk. Converting month-to-month customers to annual contracts is the single highest-leverage action available.

---

### 1.3 Internet Service — Fiber Optic at Risk

| Internet Service | Churn Rate |
|---|---|
| Fiber optic | ~42% |
| DSL | ~19% |
| No internet | ~7% |

Fiber optic customers are paying premium prices but experiencing service or value dissatisfaction. Competitors may be undercutting on price or offering faster speeds at lower cost.

---

### 1.4 Churn by Age Group

| Age Group | Churn Rate | Key Driver |
|---|---|---|
| Young (18-29) | ~28% | Price sensitivity, competitive switching |
| Middle (30-49) | ~25% | Contract flexibility, family plan splits |
| Senior (50+) | ~30% | Tech complexity, support friction |

Seniors churn at the highest rate despite typically being long-tenure customers — a clear indicator of **unmet support needs**, not price sensitivity.

---

### 1.5 Payment Method Correlation

| Payment Method | Churn Rate |
|---|---|
| Electronic check | ~46% |
| Mailed check | ~24% |
| Bank transfer (auto) | ~17% |
| Credit card (auto) | ~15% |

Customers paying via electronic check have the **highest churn rate by far**. Auto-pay customers are significantly more "sticky." This suggests that **payment friction correlates with disengagement**.

---

### 1.6 New Customer Risk Window

- Over **40% of all churn** occurs within the first 12 months
- Average tenure at churn: **~14 months**
- Customers who survive past month 24 have a **< 10% churn probability**

The first year is make-or-break. Customers who don't achieve value quickly will leave before becoming profitable.

---

### 1.7 Top 10 High-Value Customers Lost

Based on Total Charges, the top 10 churned customers each had lifetime values of **$4,000–$8,000**. Combined revenue loss from these 10 alone exceeds **$55,000**. Many had month-to-month contracts and Fiber optic service — both predictable risk flags.

---

## 2. Predictive Risk Segmentation

Our rule-based + logistic regression model assigns every customer a **Churn Risk Score (0–100)**:

| Risk Category | Score Range | Customers | Actual Churn Rate |
|---|---|---|---|
| 🔴 High Risk | 70–100 | ~1,400 | ~68% |
| 🟡 Medium Risk | 45–69 | ~3,100 | ~27% |
| 🟢 Low Risk | 0–44 | ~2,543 | ~6% |

**Retention opportunity:** ~820 High-Risk customers have **not yet churned** — these are the immediate priority for outreach.

---

## 3. Actionable Retention Strategies

### Strategy 1 — Contract Upgrade Incentive Program
**Target:** Month-to-month customers with tenure > 6 months and ChurnRisk > 50

**Action:**
- Offer 15% discount for switching to a 1-year plan
- Offer 3 free months + priority support for switching to a 2-year plan
- Deploy via in-app banner, email, and proactive agent call

**Projected Impact:**
- If 20% of 2,100 at-risk month-to-month customers upgrade → 420 retentions
- Avg monthly value: $66 → **$330,000 annual revenue saved**
- Cost of incentive: ~$60,000 | **Net gain: $270,000/year**

---

### Strategy 2 — New Customer 90-Day Success Program
**Target:** All customers in months 1–12 (tenure < 12)

**Action:**
- Day 7: Welcome call + usage tips
- Day 30: Satisfaction check-in + proactive issue resolution
- Day 60: Feature education (reduce underutilisation)
- Day 90: Loyalty reward (bill credit or free add-on)

**Projected Impact:**
- Estimated 15% reduction in first-year churn
- 7,043 customers × ~35% are in months 1–12 ≈ 2,465 customers
- Reducing churn from 43% to ~37% saves ~148 customers
- **Annual revenue impact: ~$117,000**

---

### Strategy 3 — Auto-Pay Enrollment Drive
**Target:** Electronic check customers (highest churn segment)

**Action:**
- Offer $5/month bill credit for switching to auto-pay (bank transfer or credit card)
- Communicate via SMS, email, and agent upsell during service calls
- One-time enrollment bonus: $10 account credit

**Projected Impact:**
- ~34% of base uses e-check (~2,395 customers)
- If 30% convert to auto-pay → 718 customers with projected churn reduction from 46% → 17%
- Potential: **208 retained customers × $55 avg monthly = $137,000/year saved**
- Incentive cost: ~$43,000 | **Net gain: $94,000/year**

---

## 4. Business Impact Summary

| Strategy | Annual Revenue Saved | Implementation Cost | Net ROI |
|---|---|---|---|
| Contract upgrade program | $330,000 | $60,000 | **450%** |
| 90-day success program | $117,000 | $35,000 | **234%** |
| Auto-pay enrollment | $137,000 | $43,000 | **219%** |
| **Combined** | **$584,000** | **$138,000** | **323%** |

> Retaining just **10% more of at-risk customers** would recover approximately **$1.7M/year** in annualised revenue from the current churn pool.

---

## 5. Recommendations Summary

1. **Immediately target** the ~820 High-Risk customers who haven't churned yet with personalised retention offers.
2. **Prioritise contract upgrades** — the highest ROI, most straightforward intervention.
3. **Build a Customer Health Score** (already built: ChurnRisk column) into CRM workflows so agents can see at-risk customers in real-time.
4. **Investigate fiber optic quality** — 42% churn rate suggests a service-level or pricing issue, not just a contract issue.
5. **Create a Senior Support Tier** — seniors (50+) churn at 30% but respond well to dedicated support and simplified billing.

---

## 6. Appendix — Data & Methodology

- **Dataset:** 7,043 synthetic records based on IBM Telco Churn schema
- **Churn Rate Calibration:** Weighted probability by contract type, tenure, monthly charges, internet service, and payment method
- **Feature Engineering:** TenureGroup, RevenueSegment, AgeGroup, ChurnRisk score
- **SQL Analysis:** 10 business queries run via SQLite
- **Predictive Model:** Logistic Regression (scikit-learn) — AUC-ROC ≈ 0.84
- **Dashboard:** Interactive HTML/Chart.js with 9 visuals + full filter support

---

*Report generated by ChurnIQ Analytics · For internal use only · April 2026*
