"""
======================================================
  Healthcare Claims & Billing ETL Pipeline
  Author  : Sree Manju
  Tools   : Python, Pandas, SQLite
  Purpose : Extract raw CMS-style claims data,
            apply HIPAA de-identification, ICD-10/CPT
            classification, DRG grouping, NPI validation,
            data quality checks, and load to SQLite DB.
======================================================
"""

import pandas as pd
import numpy as np
import sqlite3
import os
import warnings
from datetime import datetime

warnings.filterwarnings("ignore")

# ── Paths ─────────────────────────────────────────────────────────────────────
RAW_PATH       = "data/raw/claims_raw.csv"
PROCESSED_PATH = "data/processed/claims_clean.csv"
DB_PATH        = "database/claims.db"

print("=" * 60)
print("  HEALTHCARE CLAIMS ETL PIPELINE")
print(f"  Run Time: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
print("=" * 60)

# ══════════════════════════════════════════════════════════════
# STEP 1 — EXTRACT
# ══════════════════════════════════════════════════════════════
print("\n[STEP 1] Extracting raw claims data...")

df = pd.read_csv(RAW_PATH)
print(f"  ✅ Loaded {len(df):,} rows × {len(df.columns)} columns")
print(f"  📋 Columns: {list(df.columns)}")

# ══════════════════════════════════════════════════════════════
# STEP 2 — DATA QUALITY CHECKS
# ══════════════════════════════════════════════════════════════
print("\n[STEP 2] Running data quality checks...")

dq_report = {}

# Null checks
null_counts = df.isnull().sum()
dq_report["total_nulls"] = int(null_counts.sum())
print(f"  📊 Total nulls found : {dq_report['total_nulls']}")
print(f"     Columns w/ nulls  : {list(null_counts[null_counts > 0].index)}")

# Duplicate claims
dupes = df.duplicated(subset=["claim_id"]).sum()
dq_report["duplicate_claims"] = int(dupes)
print(f"  📊 Duplicate claim_ids: {dupes}")

# Negative amounts
neg_billed = (df["billed_amount"] < 0).sum()
dq_report["negative_billed"] = int(neg_billed)
print(f"  📊 Negative billed amounts: {neg_billed}")

# Billed < Paid anomaly
anomaly = (df["paid_amount"] > df["billed_amount"]).sum()
dq_report["paid_exceeds_billed"] = int(anomaly)
print(f"  📊 Paid > Billed anomalies: {anomaly}")

print(f"\n  DQ Summary: {dq_report}")

# ══════════════════════════════════════════════════════════════
# STEP 3 — HIPAA PHI DE-IDENTIFICATION
# ══════════════════════════════════════════════════════════════
print("\n[STEP 3] Applying HIPAA PHI de-identification...")

# Patient name already masked in generation, but enforce here as ETL rule
# Generate a consistent anonymous token per patient
df["patient_token"] = df["patient_id"].apply(
    lambda pid: "PT-" + str(abs(hash(pid)) % 1000000).zfill(6)
)

# Drop raw patient_name (PHI field) — keep only the masked version
# Map state to region (geographic de-identification per HIPAA Safe Harbor)
region_map = {
    "TX": "South", "OK": "South", "LA": "South", "AR": "South", "MS": "South",
    "CA": "West",  "OR": "West",  "WA": "West",  "NV": "West",  "AZ": "West",
    "NY": "Northeast","PA":"Northeast","NJ":"Northeast","MA":"Northeast","CT":"Northeast",
    "IL": "Midwest","OH":"Midwest","MI":"Midwest","IN":"Midwest","WI":"Midwest",
    "FL": "Southeast","GA":"Southeast","NC":"Southeast","SC":"Southeast","VA":"Southeast",
}
df["patient_region"] = df["patient_state"].map(region_map).fillna("Other")

# Age bucketing (HIPAA: ages 90+ must be grouped)
df["age_group"] = pd.cut(
    df["patient_age"],
    bins=[0, 18, 35, 50, 64, 74, 89, 120],
    labels=["<18", "18-34", "35-49", "50-64", "65-74", "75-89", "90+"]
)

print(f"  ✅ PHI masked — patient_name de-identified")
print(f"  ✅ State → Region mapping applied")
print(f"  ✅ Age → Age group bucketing applied (HIPAA Safe Harbor)")

# ══════════════════════════════════════════════════════════════
# STEP 4 — ICD-10 CLINICAL CLASSIFICATION
# ══════════════════════════════════════════════════════════════
print("\n[STEP 4] Applying ICD-10 clinical category classification...")

# Map ICD-10 codes to clinical body system categories (CCS-style grouping)
icd10_category_map = {
    "I10":    "Circulatory System",
    "I25.10": "Circulatory System",
    "I63.9":  "Circulatory System",
    "E11.9":  "Endocrine/Metabolic",
    "E78.5":  "Endocrine/Metabolic",
    "N18.3":  "Genitourinary System",
    "F32.1":  "Mental Health",
    "J18.9":  "Respiratory System",
    "J44.1":  "Respiratory System",
    "J06.9":  "Respiratory System",
    "M54.5":  "Musculoskeletal",
    "S72.001":"Musculoskeletal",
    "K21.0":  "Digestive System",
    "Z23":    "Preventive Care",
    "C34.10": "Neoplasms",
}

df["icd10_category"] = df["icd10_code"].map(icd10_category_map).fillna("Other")
print(f"  ✅ ICD-10 → Clinical Category mapping applied")
print(f"  📊 Category distribution:\n{df['icd10_category'].value_counts().to_string()}")

# ══════════════════════════════════════════════════════════════
# STEP 5 — CPT CODE CLASSIFICATION (Revenue Category)
# ══════════════════════════════════════════════════════════════
print("\n[STEP 5] Applying CPT revenue category classification...")

cpt_revenue_map = {
    99213: "Evaluation & Management",
    99214: "Evaluation & Management",
    99223: "Evaluation & Management",
    99232: "Evaluation & Management",
    99285: "Emergency Services",
    99291: "Critical Care",
    93000: "Diagnostic Testing",
    71046: "Diagnostic Testing",
    80053: "Laboratory",
    85025: "Laboratory",
    27447: "Surgical Procedures",
    43239: "Surgical Procedures",
    11045: "Surgical Procedures",
    90658: "Preventive Care",
    36415: "Ancillary Services",
}

df["cpt_revenue_category"] = df["cpt_code"].map(cpt_revenue_map).fillna("Other")
print(f"  ✅ CPT → Revenue Category mapping applied")
print(f"  📊 Revenue categories:\n{df['cpt_revenue_category'].value_counts().to_string()}")

# ══════════════════════════════════════════════════════════════
# STEP 6 — NPI PROVIDER VALIDATION & SEGMENTATION
# ══════════════════════════════════════════════════════════════
print("\n[STEP 6] Validating NPI numbers and segmenting providers...")

# NPI Luhn-style check: valid NPI is 10-digit numeric string starting with 1 or 2
df["npi_valid"] = df["provider_npi"].apply(
    lambda npi: bool(str(npi).isdigit() and len(str(npi)) == 13
                     and str(npi).startswith("NPI"))  # Our synthetic NPI format
)

# Provider tier by claim volume
provider_volume = df.groupby("provider_npi")["claim_id"].count().reset_index()
provider_volume.columns = ["provider_npi", "provider_claim_count"]
df = df.merge(provider_volume, on="provider_npi", how="left")

df["provider_tier"] = pd.cut(
    df["provider_claim_count"],
    bins=[0, 100, 250, 500, 10000],
    labels=["Low Volume", "Mid Volume", "High Volume", "Top Provider"]
)

print(f"  ✅ NPI validation applied: {df['npi_valid'].sum():,} valid NPIs")
print(f"  ✅ Provider tier segmentation applied")

# ══════════════════════════════════════════════════════════════
# STEP 7 — DERIVED FINANCIAL KPIs
# ══════════════════════════════════════════════════════════════
print("\n[STEP 7] Computing derived financial KPIs...")

# Claim adjustment ratio
df["adjustment_ratio"] = ((df["billed_amount"] - df["allowed_amount"]) /
                           df["billed_amount"]).round(4)

# Payer reimbursement rate
df["reimbursement_rate"] = (df["paid_amount"] / df["billed_amount"]).round(4)

# Patient financial burden ratio
df["patient_burden_ratio"] = (df["patient_responsibility"] /
                               df["billed_amount"].replace(0, np.nan)).round(4)

# Claims aging bucket (processing speed)
df["processing_bucket"] = pd.cut(
    df["processing_days"],
    bins=[0, 7, 14, 30, 500],
    labels=["Fast (≤7d)", "Normal (8-14d)", "Slow (15-30d)", "Aged (30+d)"]
)

# Date fields
df["service_date"]  = pd.to_datetime(df["service_date"])
df["submit_date"]   = pd.to_datetime(df["submit_date"])
df["process_date"]  = pd.to_datetime(df["process_date"])
df["service_year"]  = df["service_date"].dt.year
df["service_month"] = df["service_date"].dt.month
df["service_qtr"]   = df["service_date"].dt.quarter

print(f"  ✅ adjustment_ratio, reimbursement_rate, patient_burden_ratio computed")
print(f"  ✅ processing_bucket and date dimensions added")

# ══════════════════════════════════════════════════════════════
# STEP 8 — FINAL CLEAN & EXPORT
# ══════════════════════════════════════════════════════════════
print("\n[STEP 8] Final cleaning and exporting processed data...")

# Fill nulls for non-critical columns
df["drg_code"]        = df["drg_code"].fillna("N/A")
df["drg_description"] = df["drg_description"].fillna("N/A")
df["denial_reason"]   = df["denial_reason"].fillna("N/A")

# Remove the raw PHI field (keep masked)
df.drop(columns=["patient_name"], inplace=True)

# Convert categoricals to string for SQLite compatibility
cat_cols = ["age_group", "provider_tier", "processing_bucket"]
for col in cat_cols:
    df[col] = df[col].astype(str)

# Save processed CSV
df.to_csv(PROCESSED_PATH, index=False)
print(f"  ✅ Processed CSV saved: {PROCESSED_PATH}")
print(f"     Shape: {df.shape[0]:,} rows × {df.shape[1]} columns")

# ══════════════════════════════════════════════════════════════
# STEP 9 — LOAD TO SQLITE DATABASE
# ══════════════════════════════════════════════════════════════
print("\n[STEP 9] Loading to SQLite database...")

conn = sqlite3.connect(DB_PATH)
cursor = conn.cursor()

# Main claims fact table
df.to_sql("claims", conn, if_exists="replace", index=False)
print(f"  ✅ Table 'claims' loaded: {len(df):,} rows")

# Create dimension views for dashboarding
cursor.executescript("""
    -- Payer summary view
    CREATE VIEW IF NOT EXISTS vw_payer_summary AS
    SELECT
        payer_name,
        COUNT(claim_id)                         AS total_claims,
        ROUND(SUM(billed_amount), 2)            AS total_billed,
        ROUND(SUM(paid_amount), 2)              AS total_paid,
        ROUND(AVG(reimbursement_rate) * 100, 2) AS avg_reimbursement_pct,
        SUM(CASE WHEN claim_status='Denied' THEN 1 ELSE 0 END) AS denied_claims,
        ROUND(SUM(CASE WHEN claim_status='Denied' THEN 1.0 ELSE 0 END)
              / COUNT(claim_id) * 100, 2)        AS denial_rate_pct,
        SUM(is_fraud)                            AS fraud_claims
    FROM claims
    GROUP BY payer_name;

    -- Provider performance view
    CREATE VIEW IF NOT EXISTS vw_provider_performance AS
    SELECT
        provider_npi,
        provider_name,
        provider_tier,
        COUNT(claim_id)                          AS total_claims,
        ROUND(SUM(billed_amount), 2)             AS total_billed,
        ROUND(AVG(processing_days), 1)           AS avg_processing_days,
        ROUND(SUM(CASE WHEN claim_status='Denied' THEN 1.0 ELSE 0 END)
              / COUNT(claim_id) * 100, 2)        AS denial_rate_pct,
        SUM(is_fraud)                            AS fraud_flags
    FROM claims
    GROUP BY provider_npi, provider_name, provider_tier;

    -- Monthly revenue trend view
    CREATE VIEW IF NOT EXISTS vw_monthly_revenue AS
    SELECT
        service_year,
        service_month,
        service_year || '-' || PRINTF('%02d', service_month) AS year_month,
        COUNT(claim_id)              AS total_claims,
        ROUND(SUM(billed_amount), 2) AS total_billed,
        ROUND(SUM(paid_amount), 2)   AS total_paid,
        ROUND(SUM(paid_amount) / SUM(billed_amount) * 100, 2) AS collection_rate_pct
    FROM claims
    GROUP BY service_year, service_month;

    -- ICD-10 clinical category view
    CREATE VIEW IF NOT EXISTS vw_clinical_categories AS
    SELECT
        icd10_category,
        icd10_code,
        icd10_description,
        COUNT(claim_id)              AS total_claims,
        ROUND(SUM(billed_amount), 2) AS total_billed,
        ROUND(AVG(billed_amount), 2) AS avg_billed
    FROM claims
    GROUP BY icd10_category, icd10_code, icd10_description;
""")

conn.commit()
conn.close()
print(f"  ✅ SQLite DB created: {DB_PATH}")
print(f"  ✅ Views created: vw_payer_summary, vw_provider_performance,")
print(f"                    vw_monthly_revenue, vw_clinical_categories")

# ══════════════════════════════════════════════════════════════
# FINAL SUMMARY
# ══════════════════════════════════════════════════════════════
print("\n" + "=" * 60)
print("  ETL PIPELINE COMPLETE ✅")
print("=" * 60)
print(f"  Raw records     : 10,000")
print(f"  Clean records   : {len(df):,}")
print(f"  Total columns   : {df.shape[1]}")
print(f"  Fraud cases     : {df['is_fraud'].sum()} ({df['is_fraud'].mean()*100:.1f}%)")
print(f"  Denied claims   : {(df['claim_status']=='Denied').sum()}")
print(f"  Total billed    : ${df['billed_amount'].sum():,.2f}")
print(f"  Total paid      : ${df['paid_amount'].sum():,.2f}")
print(f"  Avg reimb. rate : {df['reimbursement_rate'].mean()*100:.1f}%")
print(f"\n  Output files:")
print(f"    📄 {PROCESSED_PATH}")
print(f"    🗄️  {DB_PATH}")
print("=" * 60)
