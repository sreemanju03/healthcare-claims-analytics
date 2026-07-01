🏥 Healthcare Claims & Billing Analytics

An end-to-end data analytics pipeline for healthcare claims processing — covering ETL, SQL business analytics, and machine learning fraud detection using real-world inspired data.


📌 Project Overview

This project simulates a production-grade healthcare data pipeline that ingests raw claims data, transforms it into a structured database, runs SQL-based business analytics, and applies multiple ML models to detect fraudulent claims.

LayerTools UsedETL / Data ProcessingPython, PandasDatabaseSQLiteSQL AnalyticsSQLite SQLMachine LearningScikit-learn, CatBoost, XGBoostVisualizationTableau, Power BI (coming soon)


📁 Project Structure

healthcare-claims-analytics/
│
├── data/                   # Raw and processed datasets
├── database/               # SQLite database files
├── etl/                    # ETL pipeline scripts (extract, transform, load)
├── sql/                    # SQL queries for business analytics
├── ml/                     # Machine learning models for fraud detection
├── catboost_info/          # CatBoost training metadata
└── README.md


⚙️ ETL Pipeline

The ETL module handles:


Extraction — Loading raw healthcare claims CSV data
Transformation — Cleaning nulls, standardizing date formats, encoding categorical fields
Loading — Inserting structured records into a SQLite database



🔍 SQL Business Analytics

Key analytical queries include:


Total claims and reimbursement amounts by provider
Average claim processing time by diagnosis category
Claims denial rate by insurance plan
Top procedures by cost and frequency
Month-over-month claim volume trends



🤖 ML Fraud Detection Models

Four classification models were trained and evaluated to flag potentially fraudulent claims:

ModelDescriptionLogistic RegressionBaseline linear classifierRandom ForestEnsemble tree-based modelXGBoostGradient boosting for structured dataCatBoostHandles categorical features natively

Target variable: Fraudulent claim (binary: 0 / 1)

Key features used:


Claim amount
Provider type
Diagnosis code category
Number of procedures
Patient age group
Days between service and claim submission



📊 Dashboards

ToolStatusTableau🔄 In ProgressPower BI🔄 In Progress


🚀 How to Run

1. Clone the Repository

bashgit clone https://github.com/sreemanju03/healthcare-claims-analytics.git
cd healthcare-claims-analytics

2. Install Dependencies

bashpip install -r requirements.txt

3. Run ETL Pipeline

bashpython etl/etl_pipeline.py

4. Run ML Models

bashpython ml/fraud_detection.py


🛠️ Technologies


Python — ETL, data processing, ML modeling
SQLite — Relational database storage
Scikit-learn — Logistic Regression, Random Forest
XGBoost — Gradient boosting classifier
CatBoost — Categorical feature-native boosting
Tableau — Dashboard visualization (in progress)
Power BI — Dashboard visualization (in progress)



👩‍💻 Author

Sree Manju Gurram

Data Analyst | MS Engineering — Oklahoma Christian University

🔗 LinkedIn • GitHub


📄 License

This project is for portfolio and educational purposes.
