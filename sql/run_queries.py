"""
======================================================
  Healthcare Claims — SQL Analysis Runner
  Author  : Sree Manju
  Purpose : Run all 8 SQL business queries against
            claims.db and display formatted results
======================================================
"""

import sqlite3
import pandas as pd

pd.set_option("display.max_columns", None)
pd.set_option("display.width", 120)
pd.set_option("display.float_format", "{:,.2f}".format)

DB_PATH = "database/claims.db"
conn    = sqlite3.connect(DB_PATH)

queries = {

    "Q1 — Claim Denial Rate by Payer": """
        SELECT
            payer_name,
            COUNT(claim_id)                                                          AS total_claims,
            SUM(CASE WHEN claim_status = 'Denied' THEN 1 ELSE 0 END)                AS denied_claims,
            ROUND(SUM(CASE WHEN claim_status = 'Denied' THEN 1.0 ELSE 0 END)
                  / COUNT(claim_id) * 100, 2)                                        AS denial_rate_pct,
            ROUND(SUM(billed_amount), 2)                                             AS total_billed,
            ROUND(SUM(CASE WHEN claim_status='Denied' THEN billed_amount ELSE 0 END),2) AS denied_amt
        FROM claims
        GROUP BY payer_name
        ORDER BY denial_rate_pct DESC
    """,

    "Q2 — Top CPT Procedures by Billing": """
        SELECT
            cpt_code,
            cpt_description,
            cpt_revenue_category,
            COUNT(claim_id)                         AS total_claims,
            ROUND(SUM(billed_amount), 2)            AS total_billed,
            ROUND(AVG(billed_amount), 2)            AS avg_billed,
            ROUND(AVG(reimbursement_rate)*100, 2)   AS avg_reimb_pct
        FROM claims
        GROUP BY cpt_code, cpt_description, cpt_revenue_category
        ORDER BY total_billed DESC
        LIMIT 10
    """,

    "Q3 — Fraud Detection by Payer & Claim Type": """
        SELECT
            payer_name,
            claim_type,
            COUNT(claim_id)                                                        AS total_claims,
            SUM(is_fraud)                                                          AS fraud_claims,
            ROUND(SUM(is_fraud)*100.0/COUNT(claim_id), 2)                         AS fraud_rate_pct,
            ROUND(SUM(CASE WHEN is_fraud=1 THEN billed_amount ELSE 0 END), 2)     AS fraud_billed_amt
        FROM claims
        GROUP BY payer_name, claim_type
        HAVING fraud_claims > 0
        ORDER BY fraud_rate_pct DESC
        LIMIT 12
    """,

    "Q4 — Patient Financial Burden by Demographics": """
        SELECT
            age_group,
            patient_gender,
            patient_region,
            COUNT(claim_id)                           AS total_claims,
            ROUND(AVG(patient_responsibility), 2)     AS avg_patient_resp,
            ROUND(AVG(copay_amount), 2)               AS avg_copay,
            ROUND(AVG(deductible_amount), 2)          AS avg_deductible,
            ROUND(AVG(patient_burden_ratio)*100, 2)   AS avg_burden_pct
        FROM claims
        GROUP BY age_group, patient_gender, patient_region
        ORDER BY avg_patient_resp DESC
        LIMIT 15
    """,

    "Q5 — Claim Processing Time by Payer & Type": """
        SELECT
            payer_name,
            claim_type,
            COUNT(claim_id)                  AS total_claims,
            ROUND(AVG(processing_days), 1)   AS avg_days,
            MIN(processing_days)             AS min_days,
            MAX(processing_days)             AS max_days,
            SUM(CASE WHEN processing_bucket='Aged (30+d)' THEN 1 ELSE 0 END) AS aged_claims
        FROM claims
        GROUP BY payer_name, claim_type
        ORDER BY avg_days DESC
        LIMIT 15
    """,

    "Q6 — Provider Performance & Denial Rate (NPI)": """
        SELECT
            provider_name,
            provider_tier,
            COUNT(claim_id)                   AS total_claims,
            ROUND(SUM(billed_amount), 2)      AS total_billed,
            ROUND(SUM(CASE WHEN claim_status='Denied' THEN 1.0 ELSE 0 END)
                  / COUNT(claim_id)*100, 2)   AS denial_rate_pct,
            SUM(is_fraud)                     AS fraud_flags,
            ROUND(AVG(reimbursement_rate)*100,2) AS avg_reimb_pct
        FROM claims
        GROUP BY provider_name, provider_tier
        HAVING total_claims >= 100
        ORDER BY denial_rate_pct DESC
        LIMIT 12
    """,

    "Q7 — Monthly Revenue Trend (2022–2024)": """
        SELECT
            service_year || '-' || PRINTF('%02d', service_month) AS year_month,
            COUNT(claim_id)               AS total_claims,
            ROUND(SUM(billed_amount), 2)  AS total_billed,
            ROUND(SUM(paid_amount), 2)    AS total_paid,
            ROUND(SUM(paid_amount)/SUM(billed_amount)*100, 2) AS collection_rate_pct,
            SUM(CASE WHEN claim_status='Denied' THEN 1 ELSE 0 END) AS denied_claims,
            SUM(is_fraud)                 AS fraud_claims
        FROM claims
        GROUP BY service_year, service_month
        ORDER BY service_year, service_month
    """,

    "Q8 — ICD-10 Disease Category Cost & Denial Analysis": """
        SELECT
            icd10_category,
            icd10_description,
            COUNT(claim_id)                    AS total_claims,
            ROUND(SUM(billed_amount), 2)       AS total_billed,
            ROUND(AVG(billed_amount), 2)       AS avg_billed,
            ROUND(SUM(CASE WHEN claim_status='Denied' THEN 1.0 ELSE 0 END)
                  / COUNT(claim_id)*100, 2)    AS denial_rate_pct,
            ROUND(AVG(patient_responsibility),2) AS avg_patient_resp,
            SUM(is_fraud)                      AS fraud_flags
        FROM claims
        GROUP BY icd10_category, icd10_description
        ORDER BY total_billed DESC
    """,
}

# ── Run All Queries ───────────────────────────────────────────
print("=" * 80)
print("  HEALTHCARE CLAIMS — SQL ANALYSIS RESULTS")
print("=" * 80)

for title, sql in queries.items():
    print(f"\n{'─'*80}")
    print(f"  {title}")
    print(f"{'─'*80}")
    df = pd.read_sql_query(sql, conn)
    print(df.to_string(index=False))
    print(f"\n  → {len(df)} rows returned")

conn.close()
print("\n" + "=" * 80)
print("  ALL 8 QUERIES COMPLETE ✅")
print("=" * 80)
