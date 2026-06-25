-- ============================================================
--  Healthcare Claims & Billing Analysis
--  SQL Analysis Queries (8 Business KPIs)
--  Author  : Sree Manju
--  Database: SQLite (claims.db)
--  Tools   : SQL, SQLite
-- ============================================================


-- ─────────────────────────────────────────────────────────────
-- QUERY 1: Claim Denial Rate by Payer
-- Business Question: Which insurance payers deny the most claims?
-- ─────────────────────────────────────────────────────────────
SELECT
    payer_name,
    COUNT(claim_id)                                                         AS total_claims,
    SUM(CASE WHEN claim_status = 'Denied' THEN 1 ELSE 0 END)               AS denied_claims,
    ROUND(
        SUM(CASE WHEN claim_status = 'Denied' THEN 1.0 ELSE 0 END)
        / COUNT(claim_id) * 100, 2
    )                                                                        AS denial_rate_pct,
    ROUND(SUM(billed_amount), 2)                                            AS total_billed,
    ROUND(SUM(CASE WHEN claim_status = 'Denied' THEN billed_amount ELSE 0 END), 2) AS denied_billed_amt
FROM claims
GROUP BY payer_name
ORDER BY denial_rate_pct DESC;


-- ─────────────────────────────────────────────────────────────
-- QUERY 2: Top CPT Procedure Codes by Billing Amount
-- Business Question: Which procedures drive the highest revenue?
-- ─────────────────────────────────────────────────────────────
SELECT
    cpt_code,
    cpt_description,
    cpt_revenue_category,
    COUNT(claim_id)                  AS total_claims,
    ROUND(SUM(billed_amount), 2)     AS total_billed,
    ROUND(AVG(billed_amount), 2)     AS avg_billed_per_claim,
    ROUND(SUM(paid_amount), 2)       AS total_paid,
    ROUND(AVG(reimbursement_rate) * 100, 2) AS avg_reimbursement_pct
FROM claims
GROUP BY cpt_code, cpt_description, cpt_revenue_category
ORDER BY total_billed DESC
LIMIT 10;


-- ─────────────────────────────────────────────────────────────
-- QUERY 3: Fraud Detection Summary by Payer & Claim Type
-- Business Question: Where are fraudulent claims concentrated?
-- ─────────────────────────────────────────────────────────────
SELECT
    payer_name,
    claim_type,
    COUNT(claim_id)                  AS total_claims,
    SUM(is_fraud)                    AS fraud_claims,
    ROUND(SUM(is_fraud) * 100.0 / COUNT(claim_id), 2) AS fraud_rate_pct,
    ROUND(SUM(CASE WHEN is_fraud = 1 THEN billed_amount ELSE 0 END), 2) AS fraud_billed_amt,
    ROUND(AVG(CASE WHEN is_fraud = 1 THEN billed_amount END), 2)        AS avg_fraud_claim_amt
FROM claims
GROUP BY payer_name, claim_type
HAVING fraud_claims > 0
ORDER BY fraud_rate_pct DESC
LIMIT 15;


-- ─────────────────────────────────────────────────────────────
-- QUERY 4: Patient Financial Burden Analysis by Demographics
-- Business Question: Which patient groups face highest out-of-pocket costs?
-- ─────────────────────────────────────────────────────────────
SELECT
    age_group,
    patient_gender,
    patient_region,
    COUNT(claim_id)                          AS total_claims,
    ROUND(AVG(patient_responsibility), 2)    AS avg_patient_responsibility,
    ROUND(AVG(copay_amount), 2)              AS avg_copay,
    ROUND(AVG(deductible_amount), 2)         AS avg_deductible,
    ROUND(AVG(patient_burden_ratio) * 100, 2) AS avg_burden_pct,
    ROUND(SUM(patient_responsibility), 2)    AS total_patient_responsibility
FROM claims
GROUP BY age_group, patient_gender, patient_region
ORDER BY avg_patient_responsibility DESC
LIMIT 20;


-- ─────────────────────────────────────────────────────────────
-- QUERY 5: Average Claim Processing Time by Claim Type & Payer
-- Business Question: Which payers process claims slowest?
-- ─────────────────────────────────────────────────────────────
SELECT
    payer_name,
    claim_type,
    COUNT(claim_id)                    AS total_claims,
    ROUND(AVG(processing_days), 1)     AS avg_processing_days,
    MIN(processing_days)               AS min_days,
    MAX(processing_days)               AS max_days,
    SUM(CASE WHEN processing_bucket = 'Aged (30+d)' THEN 1 ELSE 0 END) AS aged_claims,
    ROUND(
        SUM(CASE WHEN processing_bucket = 'Aged (30+d)' THEN 1.0 ELSE 0 END)
        / COUNT(claim_id) * 100, 2
    )                                   AS aged_claims_pct
FROM claims
GROUP BY payer_name, claim_type
ORDER BY avg_processing_days DESC;


-- ─────────────────────────────────────────────────────────────
-- QUERY 6: Provider Performance & Rejection Rate (NPI Analysis)
-- Business Question: Which providers have highest denial and fraud rates?
-- ─────────────────────────────────────────────────────────────
SELECT
    provider_npi,
    provider_name,
    provider_tier,
    COUNT(claim_id)                   AS total_claims,
    ROUND(SUM(billed_amount), 2)      AS total_billed,
    ROUND(AVG(billed_amount), 2)      AS avg_claim_amount,
    ROUND(
        SUM(CASE WHEN claim_status = 'Denied' THEN 1.0 ELSE 0 END)
        / COUNT(claim_id) * 100, 2
    )                                  AS denial_rate_pct,
    SUM(is_fraud)                      AS fraud_flags,
    ROUND(AVG(reimbursement_rate) * 100, 2) AS avg_reimbursement_pct
FROM claims
GROUP BY provider_npi, provider_name, provider_tier
HAVING total_claims >= 100
ORDER BY denial_rate_pct DESC
LIMIT 15;


-- ─────────────────────────────────────────────────────────────
-- QUERY 7: Monthly Revenue Trend (2022–2024)
-- Business Question: How is billing and collections trending over time?
-- ─────────────────────────────────────────────────────────────
SELECT
    service_year,
    service_month,
    service_year || '-' || PRINTF('%02d', service_month) AS year_month,
    COUNT(claim_id)               AS total_claims,
    ROUND(SUM(billed_amount), 2)  AS total_billed,
    ROUND(SUM(allowed_amount), 2) AS total_allowed,
    ROUND(SUM(paid_amount), 2)    AS total_paid,
    ROUND(
        SUM(paid_amount) / SUM(billed_amount) * 100, 2
    )                              AS collection_rate_pct,
    SUM(CASE WHEN claim_status = 'Denied' THEN 1 ELSE 0 END) AS denied_claims,
    SUM(is_fraud)                  AS fraud_claims
FROM claims
GROUP BY service_year, service_month
ORDER BY service_year, service_month;


-- ─────────────────────────────────────────────────────────────
-- QUERY 8: ICD-10 Disease Category Revenue & Denial Analysis
-- Business Question: Which diagnosis categories have highest cost & denial burden?
-- ─────────────────────────────────────────────────────────────
SELECT
    icd10_category,
    icd10_code,
    icd10_description,
    COUNT(claim_id)                   AS total_claims,
    ROUND(SUM(billed_amount), 2)      AS total_billed,
    ROUND(AVG(billed_amount), 2)      AS avg_billed,
    ROUND(SUM(paid_amount), 2)        AS total_paid,
    ROUND(
        SUM(CASE WHEN claim_status = 'Denied' THEN 1.0 ELSE 0 END)
        / COUNT(claim_id) * 100, 2
    )                                  AS denial_rate_pct,
    ROUND(AVG(patient_responsibility), 2) AS avg_patient_responsibility,
    SUM(is_fraud)                      AS fraud_flags
FROM claims
GROUP BY icd10_category, icd10_code, icd10_description
ORDER BY total_billed DESC;
