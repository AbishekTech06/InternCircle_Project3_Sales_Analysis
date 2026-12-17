# Project 03: E-Commerce Sales Trend & Customer Analysis

An end-to-end exploratory sales and customer analysis for a simulated Indian e-commerce business in 2025 (amounts in INR). Built as an original, beginner-friendly Python data analysis project.

## Project Summary

This project answers four core business questions for management:
1. **Monthly Trends:** Which months brought the highest and lowest revenue in 2025, and how did sales grow month over month?
2. **Category Performance:** Which of the 5 product categories earn the most revenue, drive the most orders, and have the highest average order value?
3. **Customer Value & 80/20 Check:** How much revenue comes from the top 10% and top 20% of customers, and how do customer segments compare?
4. **Actionable Recommendations:** Three specific, number-backed actions to grow revenue and retain top buyers.

## Project Structure

```text
InternCircle_Project3_Sales_Analysis/
├── data/
│   └── orders.csv              # Generated 2025 orders dataset (~5,020 raw rows)
├── charts/                     # Saved PNG visualizations exported from the notebook
│   ├── monthly_revenue_trend.png
│   ├── category_revenue.png
│   ├── month_category_heatmap.png
│   └── customer_segments_pareto.png
├── generate_data.py            # Reproducible data generator script (seed = 202503)
├── sales_analysis.ipynb        # Step-by-step analysis notebook with saved outputs
├── build_brief.py              # Script to build the one-page executive brief PDF
├── business_brief.pdf          # One-page non-technical management summary
├── requirements.txt            # Python dependencies
└── README.md                   # Project overview, setup instructions, and assumptions
```

## How to Run

1. **Create and activate a virtual environment (Windows PowerShell):**
   ```powershell
   python -m venv .venv
   .\.venv\Scripts\Activate.ps1
   ```
2. **Install required packages:**
   ```powershell
   pip install -r requirements.txt
   ```
3. **Generate the dataset (`data/orders.csv`):**
   ```powershell
   python generate_data.py
   ```
4. **Run the Jupyter notebook from top to bottom:**
   ```powershell
   jupyter nbconvert --to notebook --execute --inplace sales_analysis.ipynb
   ```
   Or open `sales_analysis.ipynb` in Jupyter / VS Code and click **Run All**.
5. **Generate the one-page PDF brief (`business_brief.pdf`):**
   ```powershell
   python build_brief.py
   ```

## Simulated Data Note & Key Assumptions

> **Important:** `data/orders.csv` is **generated (simulated) data**, not real customer transaction records. It was created with `generate_data.py` using a fixed random seed (`202503`) for full reproducibility.

Key modeling assumptions built into the simulation:
- **Time Period & Currency:** 5,000 base orders spread across calendar year 2025 (`2025-01-01` to `2025-12-31`), priced in Indian Rupees (INR).
- **Seasonality:** Order volume and basket size peak in **October–November** (simulating Navratri, Dussehra, and Diwali festive shopping) and dip in **February** and **June**. Weekends carry slightly higher order volume than weekdays.
- **Product Categories (5):** `Electronics`, `Home & Kitchen`, `Fashion`, `Beauty & Personal Care`, and `Books & Stationery`, each modeled with a distinct lognormal price distribution and order share.
- **Customer Tiers (600 Customers):** Customers (`CUST-001` to `CUST-600`) are drawn from three behavioral tiers (VIP, Regular, and Occasional) with different order frequencies and basket multipliers so Pareto concentration can be tested realistically.
- **Intentional Data Quality Issues:** 20 exact duplicate rows and 50 missing values across `amount`, `category`, `city`, and `payment_method` are intentionally injected so the notebook performs real-world data cleaning before analysis.
