
# 🌙 Zippto Night Owl Analytics

An end-to-end data analytics project analysing night delivery performance using Python, SQL, DuckDB, Streamlit and Plotly.

## 📌 Project Overview

This project evaluates Zippto's night delivery operations after launch on 28 September 2026.

The analysis covers 16 weeks of order data, including data cleaning, business performance metrics, profitability, customer repeat behaviour, refunds and an experimental free-delivery campaign.

## 🎯 Business Objectives

- Measure night delivery demand.
- Compare day and night order performance.
- Evaluate delivery reliability.
- Calculate contribution margin.
- Identify city-level profitability challenges.
- Analyse customer repeat behaviour.
- Evaluate the free-delivery experiment.

## 🛠️ Technologies Used

- Python
- Pandas and NumPy
- DuckDB and SQL
- Streamlit
- Plotly
- SciPy

## 📂 Project Structure

```text
Zippto-Night-Owl-Analysis/
├── data/
│   ├── raw/
│   └── processed/
├── dashboard/
│   └── app.py
├── reports/
│   └── night_owl_analysis_report.md
├── sql/
│   └── business_questions.sql
├── clean_data.py
├── check_data.py
├── questions.md
├── requirements.txt
├── .gitignore
└── README.md
```

## 🧹 Data Cleaning

The cleaning process included:

- Standardising city names.
- Converting UTC timestamps to IST.
- Removing 3,702 duplicate order rows.
- Removing test orders.
- Linking refund records to original orders.
- Preparing cleaned data for SQL analysis.

## 📊 Key Findings

| Metric | Result |
|---|---:|
| Delivered orders after cleaning | 316,981 |
| Night order share | 16.89% |
| Day average order value | ₹575.30 |
| Night average order value | ₹475.08 |
| Day on-time delivery | 66.58% |
| Night on-time delivery | 80.31% |
| Day contribution per order | ₹94.88 |
| Night contribution per order | -₹25.62 |
| Night repeat rate | 85.72% |
| Day refund rate | 1.81% |
| Night refund rate | 2.72% |
| Free-delivery experiment lift | +14.85% |

## 🏙️ City-Level Insight

Hyderabad recorded the most negative night contribution per order at -₹56.49, followed by Gurugram at -₹55.24.

## 🚀 Run the Dashboard

### 1. Clone the repository

```bash
git clone https://github.com/sripujitha000/Zippto-Night-Owl-Analysis.git
cd Zippto-Night-Owl-Analysis
```

### 2. Create and activate a virtual environment

```bash
python -m venv .venv
```

Windows PowerShell:

```powershell
.venv\Scripts\Activate.ps1
```

### 3. Install dependencies

```bash
pip install -r requirements.txt
```

### 4. Prepare the data

Place the assignment-provided data files in the appropriate `data/raw/` directory, following the assignment's data-sharing requirements.

Run:

```bash
python clean_data.py
```

### 5. Launch the dashboard

```bash
streamlit run dashboard/app.py
```

## 📈 Business Recommendations

1. Review night operating costs in Hyderabad and Gurugram.
2. Investigate the higher night refund rate.
3. Evaluate free-delivery promotions against their profitability.
4. Continue monitoring night delivery reliability.
5. Improve allocation of night operating resources.

## 📄 Project Report

See `reports/night_owl_analysis_report.md` for the detailed business analysis.

## 👩‍💻 Author

**Sri Pujitha Teki**

GitHub: https://github.com/sripujitha000

LinkedIn: https://www.linkedin.com/in/sri-pujitha-teki-b86776366/
