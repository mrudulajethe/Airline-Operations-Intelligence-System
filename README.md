# Airline Operations Intelligence System

## Overview

Airline Operations Intelligence System is an end-to-end data engineering, analytics, and machine learning project designed to analyze international airline departure operations.

The system ingests public aviation data, cleans and loads it into PostgreSQL, transforms it using dbt, orchestrates workflows with Airflow, trains an XGBoost delay-risk proxy model, and presents operational insights through a Streamlit dashboard.

This project is designed to demonstrate practical skills across data engineering, machine learning engineering, analytics engineering, and business intelligence.

---

## Problem Statement

Airline operations are affected by multiple factors including route demand, airport congestion, carrier activity, seasonal travel peaks, and operational disruptions.

This project helps explain and predict operational pressure across:

- Airport congestion
- Carrier performance trends
- Route reliability
- Peak travel periods
- Scenario-based delay risk
- Storm-day and peak-travel what-if conditions

The current version uses the DOT International Report Departures dataset. Since this dataset does not contain actual delay-minute fields, the machine learning model uses a proxy delay-risk label based on operational pressure features. Future versions can incorporate BTS on-time performance data for true delay cause decomposition.

---

## Key Features

- Automated data cleaning pipeline
- PostgreSQL database loading
- SQL analytics views
- dbt staging and mart models
- Airport congestion analysis
- Carrier performance trend analysis
- Route reliability ranking
- Airport heatmap
- XGBoost delay-risk proxy model
- What-if scenario analysis for storm and peak travel days
- Streamlit analytics dashboard
- Airflow orchestration through Docker

---

## Tech Stack

| Category | Tools |
|---|---|
| Programming | Python |
| Database | PostgreSQL |
| Data Transformation | SQL, dbt |
| Orchestration | Apache Airflow |
| Machine Learning | XGBoost, scikit-learn |
| Dashboard | Streamlit, Plotly |
| Containerization | Docker, Docker Compose |
| Data Processing | pandas, NumPy |

---

## Data Source

Primary dataset:

DOT International Report Departures  
https://data.transportation.gov/Aviation/International_Report_Departures/innc-gbgc/about_data

The dataset includes international commercial departure volume by:

- Date
- U.S. gateway airport
- Foreign airport
- Carrier
- Scheduled departures
- Charter departures
- Total departures

Note: The raw CSV file is not included in this repository because it is large. To run the project, download the dataset and place it here:

```text
data/raw/International_Report_Departures_20260426.csv
```

---

## Project Architecture

```text
Raw DOT CSV
   ↓
Python Cleaning Pipeline
   ↓
PostgreSQL Raw Table
   ↓
SQL Views + dbt Models
   ↓
Feature Engineering
   ↓
XGBoost Delay-Risk Proxy Model
   ↓
Streamlit Dashboard
   ↓
Airflow-Orchestrated Pipeline
```

---

## Folder Structure

```text
airline-operations-intelligence/
│
├── app/
│   └── streamlit_app.py
│
├── dags/
│   └── airline_ops_pipeline.py
│
├── data/
│   ├── raw/
│   ├── processed/
│   └── sample/
│
├── dbt_airline_ops/
│   ├── dbt_project.yml
│   └── models/
│       ├── staging/
│       ├── marts/
│       └── metrics/
│
├── sql/
│   ├── create_tables.sql
│   ├── analytical_queries.sql
│   └── create_analytics_views.sql
│
├── src/
│   ├── extract/
│   │   └── clean_departures_data.py
│   ├── load/
│   │   ├── load_departures_to_postgres.py
│   │   ├── check_postgres_data.py
│   │   ├── create_analytics_views.py
│   │   └── run_analytics_queries.py
│   ├── features/
│   │   └── build_model_dataset.py
│   ├── models/
│   │   ├── train_xgboost_delay_proxy.py
│   │   ├── predict_delay_risk.py
│   │   └── model_utils.py
│   └── utils/
│       └── db.py
│
├── models/
├── reports/
├── docker-compose.yml
├── requirements.txt
├── .env.example
├── .env.airflow.example
├── .gitignore
└── README.md
```

---

## Setup Instructions

### 1. Clone the repository

```bash
git clone https://github.com/your-username/airline-operations-intelligence.git
cd airline-operations-intelligence
```

### 2. Create virtual environment

```bash
python3 -m venv .venv
source .venv/bin/activate
```

### 3. Install dependencies

```bash
pip install -r requirements.txt
```

### 4. Create environment file

```bash
cp .env.example .env
```


### 5. Add the raw dataset

Download the DOT International Report Departures CSV and place it here:

```text
data/raw/International_Report_Departures_20260426.csv
```


---


## Running PostgreSQL with Docker

Start PostgreSQL:

```bash
docker compose up -d postgres
```

Verify:

```bash
docker ps
```

PostgreSQL will be available locally on:

```text
localhost:5433
```

---

## Run the Data Pipeline Manually

### 1. Clean raw data

```bash
PYTHONPATH=. python src/extract/clean_departures_data.py
```

### 2. Load cleaned data into PostgreSQL

```bash
PYTHONPATH=. python src/load/load_departures_to_postgres.py
```

### 3. Create analytics views

```bash
PYTHONPATH=. python src/load/create_analytics_views.py
```

### 4. Check database tables

```bash
PYTHONPATH=. python src/load/check_postgres_data.py
```

---

## Run dbt Models

Create the dbt profile:

```bash
mkdir -p ~/.dbt
touch ~/.dbt/profiles.yml
```

Add:

```yaml
dbt_airline_ops:
  target: dev
  outputs:
    dev:
      type: postgres
      host: localhost
      user: airline_user
      password: airline_password
      port: 5433
      dbname: airline_ops
      schema: public
      threads: 4
```

Run dbt:

```bash
cd dbt_airline_ops
dbt debug
dbt run
dbt test
cd ..
```

---

## Train the XGBoost Model

Build the model dataset:

```bash
PYTHONPATH=. python src/features/build_model_dataset.py
```

Train the model:

```bash
PYTHONPATH=. python src/models/train_xgboost_delay_proxy.py
```

Test prediction:

```bash
PYTHONPATH=. python src/models/predict_delay_risk.py
```

---

## Run the Streamlit Dashboard

```bash
PYTHONPATH=. streamlit run app/streamlit_app.py
```


The dashboard includes:

- Executive KPIs
- Monthly departure trends
- Top U.S. gateway airports
- Top carriers
- Route reliability ranking
- Airport congestion heatmap
- XGBoost-powered what-if scenario analysis


---

## Run Airflow with Docker

Create the Airflow environment file:

```bash
cp .env.airflow.example .env.airflow
```

Start services:

```bash
docker compose down
docker compose up -d postgres
docker compose up -d airflow
```

Open Airflow:

```text
http://localhost:8081
```

Login:

```text
username: admin
password: admin
```

Trigger the DAG:

```text
airline_ops_intelligence_pipeline
```

The DAG runs:

```text
clean data
→ load PostgreSQL
→ create analytics views
→ run dbt
→ test dbt
→ build model dataset
→ train XGBoost model
```

## Machine Learning Approach

The current model is an XGBoost classifier that predicts a proxy high-delay-risk label.

Features include:

- Year
- Month
- Quarter
- U.S. gateway airport
- Foreign airport
- Carrier
- Operation type
- Total departures
- Scheduled departures
- Charter departures
- Scheduled share
- Charter share
- Airport monthly volume
- Route monthly volume
- Carrier monthly volume
- Congestion proxy score
- Reliability proxy score
- Peak travel month flag

Because the current dataset does not include actual delay minutes, the target variable is generated using a proxy operational risk score. This is clearly documented so the project remains transparent and defensible.

---

## What-If Scenario Analysis

The dashboard supports scenario analysis for:

- Normal operations
- Storm day
- Peak travel day
- Storm + peak travel day

Scenario adjustments modify operational features such as:

- Congestion score
- Airport monthly volume
- Route monthly volume
- Reliability score
- Peak travel flag

The trained XGBoost model then estimates the scenario-adjusted delay-risk probability.

---

## Current Limitations

- The DOT International Report Departures dataset does not include true delay-minute fields.
- Delay category decomposition is not yet based on real BTS delay-cause data.
- Weather, carrier, NAS, security, and late aircraft delay categories will require an additional BTS on-time performance dataset.
- The current model predicts proxy operational risk rather than confirmed delay outcomes.

---

## Future Improvements

- Add BTS on-time performance delay-cause dataset
- Add true delay category decomposition:
  - Weather delay
  - Carrier delay
  - NAS delay
  - Security delay
  - Late aircraft delay
- Add missed connection risk simulation
- Add airport latitude and longitude for geographic maps
- Deploy Streamlit dashboard to Streamlit Community Cloud or Render
- Add CI/CD with GitHub Actions
- Add model explainability with SHAP
- Add model monitoring and drift tracking