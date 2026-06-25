"""
======================================================
  Healthcare Claims — Fraud Detection ML Pipeline
  Author  : Sree Manju
  Models  : Random Forest, XGBoost, LightGBM, CatBoost
  Target  : is_fraud (Binary Classification)
  Tools   : scikit-learn, XGBoost, LightGBM, CatBoost
======================================================
"""

import pandas as pd
import numpy as np
import sqlite3
import warnings
import os
warnings.filterwarnings("ignore")

from sklearn.model_selection   import train_test_split, StratifiedKFold, cross_val_score
from sklearn.ensemble          import RandomForestClassifier
from sklearn.preprocessing     import LabelEncoder
from sklearn.metrics           import (accuracy_score, precision_score, recall_score,
                                       f1_score, roc_auc_score, confusion_matrix,
                                       classification_report)
import xgboost  as xgb
import lightgbm as lgb
import catboost as cb

print("=" * 70)
print("  HEALTHCARE CLAIMS FRAUD DETECTION — ML PIPELINE")
print("=" * 70)

# ══════════════════════════════════════════════════════════════
# STEP 1 — LOAD DATA FROM SQLITE
# ══════════════════════════════════════════════════════════════
print("\n[STEP 1] Loading data from SQLite...")

conn = sqlite3.connect("database/claims.db")
df   = pd.read_sql_query("SELECT * FROM claims", conn)
conn.close()

print(f"  ✅ Loaded {len(df):,} rows × {df.shape[1]} columns")
print(f"  📊 Fraud distribution:")
print(f"     Non-Fraud : {(df['is_fraud']==0).sum():,} ({(df['is_fraud']==0).mean()*100:.1f}%)")
print(f"     Fraud     : {(df['is_fraud']==1).sum():,} ({(df['is_fraud']==1).mean()*100:.1f}%)")
print(f"  ⚠️  Imbalanced dataset — class weights will be applied")

# ══════════════════════════════════════════════════════════════
# STEP 2 — FEATURE ENGINEERING
# ══════════════════════════════════════════════════════════════
print("\n[STEP 2] Feature engineering...")

# Numeric features
num_features = [
    "patient_age", "billed_amount", "allowed_amount", "paid_amount",
    "copay_amount", "deductible_amount", "patient_responsibility",
    "processing_days", "adjustment_ratio", "reimbursement_rate",
    "patient_burden_ratio", "provider_claim_count",
    "service_year", "service_month", "service_qtr"
]

# Categorical features to encode
cat_features = [
    "payer_name", "claim_type", "patient_gender", "patient_region",
    "icd10_category", "cpt_revenue_category", "provider_tier",
    "processing_bucket", "age_group", "claim_status"
]

# Label encode categoricals
le = LabelEncoder()
df_ml = df.copy()
for col in cat_features:
    df_ml[col] = df_ml[col].astype(str)
    df_ml[col] = le.fit_transform(df_ml[col])

# Final feature set
features = num_features + cat_features
X = df_ml[features].fillna(0)
y = df_ml["is_fraud"]

print(f"  ✅ Features used : {len(features)}")
print(f"  ✅ Numeric       : {len(num_features)}")
print(f"  ✅ Categorical   : {len(cat_features)} (label encoded)")

# ══════════════════════════════════════════════════════════════
# STEP 3 — TRAIN / TEST SPLIT (Stratified)
# ══════════════════════════════════════════════════════════════
print("\n[STEP 3] Splitting data (80/20 stratified)...")

X_train, X_test, y_train, y_test = train_test_split(
    X, y, test_size=0.2, random_state=42, stratify=y
)

print(f"  ✅ Train set : {len(X_train):,} rows (Fraud: {y_train.sum()})")
print(f"  ✅ Test set  : {len(X_test):,}  rows (Fraud: {y_test.sum()})")

# Class weight ratio for imbalanced data
fraud_ratio = int((y == 0).sum() / (y == 1).sum())
print(f"  ✅ Class weight ratio (neg/pos): {fraud_ratio}:1")

# ══════════════════════════════════════════════════════════════
# STEP 4 — DEFINE ALL 4 MODELS
# ══════════════════════════════════════════════════════════════
print("\n[STEP 4] Initializing 4 ML models...")

models = {

    "Random Forest": RandomForestClassifier(
        n_estimators      = 200,
        max_depth         = 10,
        class_weight      = "balanced",   # handles imbalanced fraud data
        random_state      = 42,
        n_jobs            = -1
    ),

    "XGBoost": xgb.XGBClassifier(
        n_estimators      = 200,
        max_depth         = 6,
        learning_rate     = 0.1,
        scale_pos_weight  = fraud_ratio,  # handles imbalanced fraud data
        use_label_encoder = False,
        eval_metric       = "logloss",
        random_state      = 42,
        verbosity         = 0
    ),

    "LightGBM": lgb.LGBMClassifier(
        n_estimators      = 200,
        max_depth         = 6,
        learning_rate     = 0.1,
        class_weight      = "balanced",   # handles imbalanced fraud data
        random_state      = 42,
        verbose           = -1
    ),

    "CatBoost": cb.CatBoostClassifier(
        iterations        = 200,
        depth             = 6,
        learning_rate     = 0.1,
        auto_class_weights= "Balanced",   # handles imbalanced fraud data
        random_seed       = 42,
        verbose           = 0
    ),
}

print(f"  ✅ Random Forest  — sklearn, class_weight=balanced")
print(f"  ✅ XGBoost        — scale_pos_weight={fraud_ratio}")
print(f"  ✅ LightGBM       — class_weight=balanced")
print(f"  ✅ CatBoost       — auto_class_weights=Balanced")

# ══════════════════════════════════════════════════════════════
# STEP 5 — TRAIN & EVALUATE ALL MODELS
# ══════════════════════════════════════════════════════════════
print("\n[STEP 5] Training and evaluating all models...")
print("-" * 70)

results     = {}
importances = {}

for name, model in models.items():
    print(f"\n  🔄 Training {name}...")

    # Train
    model.fit(X_train, y_train)

    # Predict
    y_pred      = model.predict(X_test)
    y_pred_prob = model.predict_proba(X_test)[:, 1]

    # Metrics
    acc       = accuracy_score(y_test, y_pred)
    precision = precision_score(y_test, y_pred, zero_division=0)
    recall    = recall_score(y_test, y_pred, zero_division=0)
    f1        = f1_score(y_test, y_pred, zero_division=0)
    roc_auc   = roc_auc_score(y_test, y_pred_prob)
    cm        = confusion_matrix(y_test, y_pred)

    results[name] = {
        "Accuracy":  round(acc, 4),
        "Precision": round(precision, 4),
        "Recall":    round(recall, 4),
        "F1 Score":  round(f1, 4),
        "ROC-AUC":   round(roc_auc, 4),
    }

    print(f"  ✅ {name} trained!")
    print(f"     Accuracy  : {acc*100:.2f}%")
    print(f"     Precision : {precision*100:.2f}%")
    print(f"     Recall    : {recall*100:.2f}%")
    print(f"     F1 Score  : {f1*100:.2f}%")
    print(f"     ROC-AUC   : {roc_auc:.4f}")
    print(f"     Confusion Matrix:\n{cm}")

    # Feature importances
    if hasattr(model, "feature_importances_"):
        importances[name] = pd.Series(
            model.feature_importances_, index=features
        ).sort_values(ascending=False)

# ══════════════════════════════════════════════════════════════
# STEP 6 — MODEL COMPARISON TABLE
# ══════════════════════════════════════════════════════════════
print("\n" + "=" * 70)
print("  MODEL COMPARISON — ALL 4 MODELS")
print("=" * 70)

results_df = pd.DataFrame(results).T
results_df = results_df.sort_values("ROC-AUC", ascending=False)
results_df_pct = results_df.copy()
for col in ["Accuracy", "Precision", "Recall", "F1 Score"]:
    results_df_pct[col] = (results_df[col] * 100).round(2).astype(str) + "%"
results_df_pct["ROC-AUC"] = results_df["ROC-AUC"].round(4)

print(results_df_pct.to_string())

best_model = results_df["ROC-AUC"].idxmax()
print(f"\n  🏆 BEST MODEL : {best_model}")
print(f"     ROC-AUC    : {results_df.loc[best_model, 'ROC-AUC']}")
print(f"     F1 Score   : {results_df.loc[best_model, 'F1 Score']*100:.2f}%")

# ══════════════════════════════════════════════════════════════
# STEP 7 — TOP FRAUD INDICATORS (Feature Importance)
# ══════════════════════════════════════════════════════════════
print("\n" + "=" * 70)
print("  TOP 10 FRAUD INDICATORS — XGBoost Feature Importance")
print("=" * 70)

if "XGBoost" in importances:
    top10 = importances["XGBoost"].head(10)
    print(f"\n  {'Feature':<30} {'Importance':>12}")
    print(f"  {'-'*42}")
    for feat, imp in top10.items():
        bar = "█" * int(imp * 300)
        print(f"  {feat:<30} {imp:>10.4f}  {bar}")

print("\n" + "=" * 70)
print("  TOP 10 FRAUD INDICATORS — Random Forest Feature Importance")
print("=" * 70)

if "Random Forest" in importances:
    top10_rf = importances["Random Forest"].head(10)
    print(f"\n  {'Feature':<30} {'Importance':>12}")
    print(f"  {'-'*42}")
    for feat, imp in top10_rf.items():
        bar = "█" * int(imp * 300)
        print(f"  {feat:<30} {imp:>10.4f}  {bar}")

# ══════════════════════════════════════════════════════════════
# STEP 8 — SAVE RESULTS REPORT
# ══════════════════════════════════════════════════════════════
print("\n[STEP 8] Saving model results report...")

report_lines = [
    "HEALTHCARE CLAIMS FRAUD DETECTION — MODEL REPORT",
    "=" * 60,
    f"Dataset     : 10,000 claims",
    f"Fraud cases : {y.sum()} ({y.mean()*100:.1f}%)",
    f"Features    : {len(features)}",
    f"Train/Test  : 80% / 20% stratified",
    "",
    "MODEL PERFORMANCE COMPARISON",
    "-" * 60,
    results_df_pct.to_string(),
    "",
    f"BEST MODEL  : {best_model}",
    f"ROC-AUC     : {results_df.loc[best_model, 'ROC-AUC']}",
    f"F1 Score    : {results_df.loc[best_model, 'F1 Score']*100:.2f}%",
    "",
    "TOP 10 FRAUD INDICATORS (XGBoost)",
    "-" * 60,
]

if "XGBoost" in importances:
    for feat, imp in importances["XGBoost"].head(10).items():
        report_lines.append(f"  {feat:<30} {imp:.4f}")

os.makedirs("ml", exist_ok=True)
with open("ml/fraud_detection_report.txt", "w") as f:
    f.write("\n".join(report_lines))

print("  ✅ Report saved: ml/fraud_detection_report.txt")

# ══════════════════════════════════════════════════════════════
# FINAL SUMMARY
# ══════════════════════════════════════════════════════════════
print("\n" + "=" * 70)
print("  FRAUD DETECTION ML PIPELINE COMPLETE ✅")
print("=" * 70)
print(f"  Models trained   : 4 (RF, XGBoost, LightGBM, CatBoost)")
print(f"  Best model       : {best_model}")
print(f"  Best ROC-AUC     : {results_df.loc[best_model, 'ROC-AUC']}")
print(f"  Features used    : {len(features)}")
print(f"  Healthcare tools : ICD-10, CPT, NPI, DRG, HIPAA encoding")
print("=" * 70)
