# Project 03: E-Commerce Sales Trend & Customer Analysis

An end-to-end exploratory sales and customer analysis for a simulated Indian e-commerce business in 2025 (amounts in INR). Built as an original, beginner-friendly Python data analysis project.

## Project Summary

This project answers four core business questions for management:
1. **Monthly Trends:** Which months brought the highest and lowest revenue in 2025, and how did sales grow month over month?
2. **Category Performance:** Which of the 5 product categories earn the most revenue, drive the most orders, and have the highest average order value?
3. **Customer Value & 80/20 Check:** How much revenue comes from the top 10% and top 20% of customers, and how do customer segments compare?
4. **Actionable Recommendations:** Three specific, number-backed actions to grow revenue and retain top buyers.

## Results

Full executive summary: **[Read the 1-page Business Brief (PDF)](business_brief.pdf)**

### Key Numbers

| Metric | Result (from `sales_analysis.ipynb`) |
| --- | --- |
| Total 2025 Revenue | INR 13,881,502.63 (INR 138.82 Lakhs) |
| Clean Orders | 4,982 (across 600 active customers; AOV INR 2,786) |
| Best Month | Nov — INR 2,103,890 (21.04 L, 701 orders) |
| Worst Month | Feb — INR 671,500 (6.71 L, 252 orders) |
| Top Category | Electronics — INR 7,244,368.4 (52.2% of revenue, 976 orders) |
| Top 10% Customers (60) | 42.3% of revenue (INR 5,872,002) |
| Top 20% Customers (120) | 60.0% of revenue (INR 8,333,952) |

### Charts

#### Monthly Revenue Trend
Revenue peaked during the festive season in November (INR 21.04 L) and hit its lowest point in February (INR 6.71 L).

![Monthly revenue trend](charts/monthly_revenue_trend.png)

#### Revenue by Category
Electronics generated over half of total revenue (52.2%), while Fashion brought the highest number of orders (1,422).

![Revenue by category](charts/category_revenue.png)

#### Monthly Revenue by Category
All five categories climbed sharply in October and November, led by Electronics and Home & Kitchen.

![Month by category revenue heatmap](charts/month_category_heatmap.png)

#### Customer Segments & 80/20 Pareto Check
The top 10% VIP segment (10.0% of customers) brought 42.3% of revenue, whereas the bottom 50% brought 14.3%.

![Customer share vs revenue share across segments](charts/customer_segments_pareto.png)

### Monthly Revenue & Growth (%)

| Month | Orders | Revenue | Revenue (Lakhs) | MoM Growth % |
| --- | ---: | ---: | ---: | ---: |
| Jan | 323 | INR 901,582 | 9.02 L | - |
| Feb | 252 | INR 671,500 | 6.71 L | -25.5% |
| Mar | 346 | INR 919,220 | 9.19 L | +36.9% |
| Apr | 366 | INR 974,455 | 9.74 L | +6.0% |
| May | 387 | INR 957,250 | 9.57 L | -1.8% |
| Jun | 318 | INR 820,555 | 8.21 L | -14.3% |
| Jul | 343 | INR 941,149 | 9.41 L | +14.7% |
| Aug | 445 | INR 1,228,166 | 12.28 L | +30.5% |
| Sep | 412 | INR 1,131,708 | 11.32 L | -7.9% |
| Oct | 571 | INR 1,797,839 | 17.98 L | +58.9% |
| Nov | 701 | INR 2,103,890 | 21.04 L | +17.0% |
| Dec | 518 | INR 1,434,187 | 14.34 L | -31.8% |

### Category Total, Average & Order Count

| Category | Total Revenue (INR) | Avg Order Value (INR) | Order Count | Revenue Share | Order Share |
| --- | ---: | ---: | ---: | ---: | ---: |
| Electronics | 7,244,368.4 | 7,422.5 | 976 | 52.2% | 19.6% |
| Home & Kitchen | 3,163,905.0 | 2,921.4 | 1,083 | 22.8% | 21.7% |
| Fashion | 2,343,270.4 | 1,647.9 | 1,422 | 16.9% | 28.5% |
| Beauty & Personal Care | 764,057.2 | 934.1 | 818 | 5.5% | 16.4% |
| Books & Stationery | 365,901.5 | 535.7 | 683 | 2.6% | 13.7% |

### Recommendations

1. **Launch a VIP Loyalty & Retention Program for the Top 10%:** Give the top **60 customers** (who bring **42.3%** of revenue, averaging **INR 97,867/year** each across **26.6 orders**) early access to festive sales, free express shipping, and priority support. Keeping 90%+ of this group active protects over 40% of annual revenue.
2. **Plan Inventory Around Oct–Nov and Run Off-Season Bundles in February:** Lock in Electronics and Home & Kitchen inventory ahead of **October–November** (**28.1%** of annual sales, **INR 3,901,729**), and launch targeted clearance bundles in **February** (currently our lowest month at **INR 671,500**) to lift off-peak revenue.
3. **Cross-Sell High-Ticket Categories to Fashion Shoppers:** Use checkout bundles and post-purchase vouchers to encourage frequent **Fashion** buyers (**1,422 orders**, **28.5%** of traffic) to add **Electronics** (AOV **INR 7,423**) or **Home & Kitchen** (AOV **INR 2,921**) items, increasing spend among the bottom 50% segment (currently **4.0 orders/year**).

For the non-technical executive summary, see **[business_brief.pdf](business_brief.pdf)**.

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
