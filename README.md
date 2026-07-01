# 🏥 Healthcare Claims & Billing Analytics Pipeline

> **End-to-end data engineering and analytics project** — ingesting raw healthcare claims, building a structured database, running SQL business intelligence queries, and deploying 4 machine learning models for fraud detection.

---

## 📊 Project Summary

| Attribute | Details |
|-----------|---------|
| **Domain** | Healthcare / Insurance |
| **Data Size** | Claims-level transactional data |
| **Pipeline Stages** | Extract → Transform → Load → Analyze → Model |
| **ML Models** | 4 classifiers (Logistic Regression, Random Forest, XGBoost, CatBoost) |
| **Dashboards** | Tableau + Power BI *(In Progress)* |
| **Database** | SQLite (structured relational storage) |
| **Languages** | Python, SQL |

---

## 🎯 Business Problem

Healthcare fraud costs the U.S. billions of dollars annually. This project simulates a **real-world claims analytics pipeline** used by insurance companies and healthcare payers to:

- Monitor claim volumes, denial rates, and reimbursement trends
- Identify patterns in provider billing behavior
- Flag potentially **fraudulent claims** using machine learning before payment is processed

---

## 🗂️ Project Architecture

```
healthcare-claims-analytics/
│
├── data/                   # Raw CSV claims data + processed outputs
├── etl/                    # Python ETL pipeline (extract, transform, load)
├── database/               # SQLite database with structured claims tables
├── sql/                    # Business intelligence SQL queries
├── ml/                     # Machine learning fraud detection models
├── catboost_info/          # CatBoost training logs and metadata
└── README.md
```

---

## ⚙️ ETL Pipeline — `etl/`

Built a fully automated Python pipeline that processes raw healthcare claims data end-to-end:

| Stage | Description |
|-------|-------------|
| **Extract** | Load raw claims CSV files into Pandas DataFrames |
| **Transform** | Handle null values, standardize date formats, encode categorical variables, engineer features |
| **Load** | Insert clean, structured records into SQLite relational database |

---

## 🔍 SQL Business Intelligence — `sql/`

Wrote **business-ready SQL queries** to answer key healthcare analytics questions:

- 📌 Total claims count and reimbursement amounts **by provider**
- ⏱️ Average claim **processing time** by diagnosis category
- ❌ Claims **denial rate** by insurance plan
- 💊 Top procedures by **cost and frequency**
- 📈 **Month-over-month** claim volume trends
- 🔍 Provider-level **outlier detection** for billing anomalies

---

## 🤖 ML Fraud Detection — `ml/`

Trained and evaluated **4 classification models** to flag potentially fraudulent claims:

| Model | Type | Strength |
|-------|------|----------|
| **Logistic Regression** | Linear | Fast baseline, interpretable |
| **Random Forest** | Ensemble | Handles non-linearity, robust |
| **XGBoost** | Gradient Boosting | High accuracy on tabular data |
| **CatBoost** | Gradient Boosting | Best for categorical-heavy features |

### Target Variable
- `is_fraud` → Binary classification: **0** (Legitimate) / **1** (Fraudulent)

### Key Features Used
| Feature | Description |
|---------|-------------|
| `claim_amount` | Total billed amount |
| `provider_type` | Specialty/category of provider |
| `diagnosis_code_category` | ICD code grouping |
| `num_procedures` | Number of procedures per claim |
| `patient_age_group` | Age bracket of patient |
| `days_to_submit` | Days between service date and claim submission |

---

## 📊 Dashboards

| Tool | Focus | Status |
|------|-------|--------|
| **Tableau** | Claims volume, denial trends, provider analysis | 🔄 In Progress |
| **Power BI** | Fraud detection KPIs, reimbursement overview | 🔄 In Progress |

---

## 🚀 How to Run

### 1. Clone the Repository
```bash
git clone https://github.com/sreemanju03/healthcare-claims-analytics.git
cd healthcare-claims-analytics
```

### 2. Install Dependencies
```bash
pip install -r requirements.txt
```

### 3. Run ETL Pipeline
```bash
python etl/etl_pipeline.py
```

### 4. Run Fraud Detection Models
```bash
python ml/fraud_detection.py
```

---

## 🛠️ Tech Stack

| Category | Tools |
|----------|-------|
| **Language** | Python |
| **Data Processing** | Pandas, NumPy |
| **Database** | SQLite |
| **Machine Learning** | Scikit-learn, XGBoost, CatBoost |
| **Visualization** | Tableau, Power BI |
| **Version Control** | Git, GitHub |

---

## 👩‍💻 Author

**Sree Manju Gurram**  
Data Analyst | MS Engineering — Oklahoma Christian University  
🔗 [LinkedIn](https://linkedin.com/in/sreemanju-023233405) &nbsp;|&nbsp; [GitHub](https://github.com/sreemanju03)

---

## 📄 License

This project is built for portfolio and educational purposes.
