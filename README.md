# InsureViz — Insurance Claims \& Risk Analytics

!\[Python](https://img.shields.io/badge/Python-3.10+-blue?logo=python\&logoColor=white)
!\[pandas](https://img.shields.io/badge/pandas-2.x-150458?logo=pandas\&logoColor=white)
!\[scikit-learn](https://img.shields.io/badge/scikit--learn-1.x-F7931E?logo=scikitlearn\&logoColor=white)
!\[SQL](https://img.shields.io/badge/SQL-SQLite-003B57?logo=sqlite\&logoColor=white)
!\[Excel](https://img.shields.io/badge/Dashboard-Excel%20%2F%20Power%20BI-217346?logo=microsoftexcel\&logoColor=white)

A full end-to-end data analytics project simulating the work of an **Insurance Data Consultant** — from raw data generation through SQL analysis, Python feature engineering, machine learning fraud detection, and an interactive Excel dashboard.

\---

## \## **Dashboard Preview**



!\[Executive Summary](outputs/fig1\_loss\_ratio.png)

!\[Monthly Trends](outputs/fig2\_monthly\_volume.png)

# Project Overview

InsureViz analyzes **14,382 synthetic insurance claims** across four product lines (Auto, Home, Health, Life) to surface actionable business insights:

* Which product lines have unsustainable loss ratios?
* What are the leading causes of high-cost claims?
* Which customers pose the highest fraud risk?
* How does geographic location correlate with claim exposure?

\---

## Tech Stack

|Layer|Tools|
|-|-|
|Data Generation|Python (`Faker`, `NumPy`)|
|Data Storage|SQLite, CSV|
|Data Analysis|Python (`pandas`, `matplotlib`, `seaborn`)|
|Machine Learning|`scikit-learn` (Random Forest Classifier)|
|Dashboard|Excel (openpyxl), Power BI compatible|
|Query Language|SQL (SQLite / PostgreSQL compatible)|

\---

## Project Structure

```
insureviz/
├── data/
│   ├── generate\_data.py       # Synthetic data generator
│   ├── customers.csv          # 5,000 customer records
│   ├── policies.csv           # 7,200 policy records
│   └── claims.csv             # 14,382 claims records
│
├── sql/
│   └── schema\_and\_queries.sql # Full schema + 8 analytical queries
│
├── notebooks/
│   └── analysis.py            # Full analysis pipeline
│
├── dashboard/
│   └── build\_dashboard.py     # Excel dashboard builder
│
└── outputs/
    ├── InsureViz\_Dashboard.xlsx   # 5-sheet Excel dashboard
    ├── insureviz.db               # SQLite database
    ├── customer\_risk\_scores.csv   # ML risk scores
    ├── monthly\_summary.csv        # Monthly aggregates
    ├── fig1\_loss\_ratio.png
    ├── fig2\_monthly\_volume.png
    ├── fig3\_claim\_causes.png
    ├── fig4\_cost\_distribution.png
    ├── fig5\_fraud\_rate.png
    ├── fig6\_state\_loss\_ratio.png
    └── fig7\_feature\_importance.png
```

\---

## Dataset

All data is synthetically generated using Python's `Faker` library and NumPy random distributions. No real personal information is used.

|Table|Records|Description|
|-|-|-|
|`customers`|5,000|Demographics, credit scores, member tenure|
|`policies`|7,200|Product line, premium, coverage, deductible|
|`claims`|14,382|Cause, amount, status, days-to-close, fraud flag|

\---

## SQL Queries

Eight production-ready analytical queries are included in `sql/schema\_and\_queries.sql`:

1. **Loss Ratio by Product Line** — total approved claims vs. premiums collected
2. **Monthly Claims Volume** — trend analysis over 24 months
3. **Top Claim Causes** — frequency and average cost by cause and product line
4. **Customer Risk Scoring** — composite score using claim history, fraud flags, and credit score
5. **Fraud Detection Summary** — fraud rate and cost differential by product line
6. **Agent Performance** — premiums written, claims on book, and fraud exposure
7. **Claims Closure Efficiency** — bucket analysis of days-to-close
8. **State-Level Risk Exposure** — geographic loss ratio and total exposure

\---

## Machine Learning — Fraud Detection Model

A **Random Forest Classifier** is trained to predict fraud probability at the customer level.

**Features used:**

* Total claims filed
* Average and max claim cost
* Historical fraud flags
* Average days to close
* Customer age
* Credit score

**Results:**

|Metric|Score|
|-|-|
|ROC-AUC|0.988|
|Accuracy|95%|
|Fraud Precision|98%|
|Fraud Recall|96%|

Customers are then assigned a risk tier (**High / Medium / Low**) based on predicted fraud probability, surfaced in both the CSV export and the Excel dashboard.

\---

## Excel Dashboard — 5 Sheets

|Sheet|Contents|
|-|-|
|**Executive Summary**|KPI cards, loss ratio table, top claim causes|
|**Monthly Trends**|Pivot table + line chart of monthly claim volume|
|**Customer Risk Scores**|Top 100 customers by risk score with color-coded tiers|
|**Fraud Analysis**|Fraud rate by product line, pie chart of flagged vs. clean|
|**State Analysis**|Geographic loss ratio table + bar chart|

\---

## Key Findings

* **Home** insurance carries the highest average claim cost ($11,200) and elevated loss ratios driven by water damage and wind/hail events
* **Collision** and **theft** account for over 60% of Auto claim volume by frequency
* Customers with **credit scores below 580** show a 3.2x higher fraud flag rate than customers above 720
* Three states consistently exceed the **70% loss ratio alert threshold**, warranting underwriting review
* Claims open **longer than 30 days** correlate with a significantly higher average claim cost across all product lines

\---

## Setup \& Usage

### Prerequisites

```bash
pip install pandas numpy matplotlib seaborn scikit-learn faker openpyxl
```

### Run the full pipeline

```bash
# 1. Generate synthetic data
python data/generate\_data.py

# 2. Run analysis, train model, export charts + SQLite DB
python notebooks/analysis.py

# 3. Build Excel dashboard
python dashboard/build\_dashboard.py
```

### Run SQL queries

```bash
sqlite3 outputs/insureviz.db < sql/schema\_and\_queries.sql
```

\---

## Resume Bullet Points

> \*Use these directly on your resume or LinkedIn:\*

* Engineered a Python data pipeline (pandas, scikit-learn) analyzing 14,000+ synthetic insurance claims to identify loss ratio drivers, claim cause patterns, and geographic risk exposure across 4 product lines
* Built a Random Forest fraud detection model achieving **0.988 ROC-AUC** and 95% accuracy, classifying 5,000 customers into High/Medium/Low risk tiers
* Wrote 8 production-ready SQL analytical queries covering loss ratios, fraud detection, agent performance, and state-level risk exposure on a normalized SQLite schema
* Designed a 5-sheet Excel dashboard with dynamic KPI cards, trend charts, and conditional formatting for executive-level insurance reporting

\---

## Author

**Sean** — CS Student, SNHU | Full-Stack \& Data Analytics  
[LinkedIn](#) · [GitHub](#)

\---

*This project uses 100% synthetic data generated for portfolio demonstration purposes.*

