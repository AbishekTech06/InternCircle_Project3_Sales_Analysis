"""
Generate a realistic simulated e-commerce dataset for 2025 (India, amounts in INR).

This script creates `data/orders.csv` with:
- ~5,000 base orders across 2025 (+ 20 duplicate rows for cleaning practice)
- 600 customers with tiered loyalty/spending behavior
- 5 product categories with distinct price levels
- Festive season peak in October and November
- Intentional missing values and duplicate rows so data cleaning is meaningful
"""

from pathlib import Path
import numpy as np
import pandas as pd

RANDOM_SEED = 202503
BASE_ORDERS = 5000
NUM_CUSTOMERS = 600


def build_daily_calendar_weights() -> tuple[pd.DatetimeIndex, np.ndarray]:
    """Create all dates in 2025 with realistic monthly and weekday weights."""
    dates = pd.date_range(start="2025-01-01", end="2025-12-31", freq="D")

    month_weights = {
        1: 0.85,  # Post-holiday cool-down
        2: 0.72,  # Quietest month
        3: 0.88,
        4: 0.90,
        5: 0.95,  # Summer sales
        6: 0.82,  # Monsoon dip
        7: 0.85,
        8: 0.98,  # Independence Day / Rakhi
        9: 1.08,  # Pre-festive buildup
        10: 1.55,  # Navratri / Dussehra festive peak
        11: 1.68,  # Diwali & wedding season peak
        12: 1.22,  # Year-end sales
    }

    # Slight weekend bump (Saturday=5, Sunday=6)
    weekday_weights = {
        0: 0.92,
        1: 0.90,
        2: 0.94,
        3: 0.95,
        4: 1.02,
        5: 1.15,
        6: 1.12,
    }

    weights = np.array(
        [month_weights[d.month] * weekday_weights[d.weekday()] for d in dates],
        dtype=float,
    )
    weights /= weights.sum()
    return dates, weights


def generate_orders(seed: int = RANDOM_SEED) -> pd.DataFrame:
    """Generate the simulated e-commerce orders DataFrame."""
    rng = np.random.default_rng(seed)

    # 1. Customer setup: 600 customers split into 3 hidden behavioral tiers
    customer_ids = np.array([f"CUST-{i:03d}" for i in range(1, NUM_CUSTOMERS + 1)])
    tier_labels = np.array(["VIP"] * 60 + ["Regular"] * 180 + ["Occasional"] * 360)
    rng.shuffle(tier_labels)

    tier_order_weight = {"VIP": 4.6, "Regular": 1.6, "Occasional": 0.55}
    tier_spend_mult = {"VIP": 1.35, "Regular": 1.00, "Occasional": 0.85}

    cust_weights = np.array([tier_order_weight[t] for t in tier_labels], dtype=float)
    cust_weights /= cust_weights.sum()
    cust_mult_map = dict(zip(customer_ids, [tier_spend_mult[t] for t in tier_labels]))

    # 2. Sample dates, customers, cities, and payment methods
    # Guarantee every customer has at least 1 order, then sample remaining orders by tier weight
    dates, date_probs = build_daily_calendar_weights()
    sampled_dates = rng.choice(dates, size=BASE_ORDERS, p=date_probs)
    extra_customers = rng.choice(customer_ids, size=BASE_ORDERS - NUM_CUSTOMERS, p=cust_weights)
    sampled_customers = np.concatenate([customer_ids, extra_customers])
    rng.shuffle(sampled_customers)

    cities = [
        "Bengaluru",
        "Mumbai",
        "Delhi NCR",
        "Hyderabad",
        "Pune",
        "Chennai",
        "Kolkata",
        "Jaipur",
        "Ahmedabad",
        "Lucknow",
    ]
    city_probs = [0.18, 0.17, 0.16, 0.11, 0.10, 0.08, 0.07, 0.05, 0.04, 0.04]
    sampled_cities = rng.choice(cities, size=BASE_ORDERS, p=city_probs)

    payment_methods = [
        "UPI",
        "Credit Card",
        "Debit Card",
        "Cash on Delivery",
        "Net Banking",
    ]
    payment_probs = [0.48, 0.21, 0.13, 0.13, 0.05]
    sampled_payments = rng.choice(payment_methods, size=BASE_ORDERS, p=payment_probs)

    # 3. Sample 5 categories with distinct INR price distributions
    categories = [
        "Electronics",
        "Home & Kitchen",
        "Fashion",
        "Beauty & Personal Care",
        "Books & Stationery",
    ]
    cat_probs = [0.20, 0.22, 0.28, 0.16, 0.14]
    sampled_categories = rng.choice(categories, size=BASE_ORDERS, p=cat_probs)

    # Lognormal parameters (mu, sigma) tuned for realistic INR order values
    cat_price_params = {
        "Electronics": (8.65, 0.55),          # ~₹5,700 median
        "Home & Kitchen": (7.75, 0.48),       # ~₹2,300 median
        "Fashion": (7.22, 0.45),              # ~₹1,370 median
        "Beauty & Personal Care": (6.62, 0.42),  # ~₹750 median
        "Books & Stationery": (6.10, 0.38),   # ~₹445 median
    }

    amounts = np.empty(BASE_ORDERS, dtype=float)
    for idx in range(BASE_ORDERS):
        cat = sampled_categories[idx]
        cust = sampled_customers[idx]
        month = pd.Timestamp(sampled_dates[idx]).month

        mu, sigma = cat_price_params[cat]
        base_price = rng.lognormal(mean=mu, sigma=sigma)

        # Festive basket size boost in Oct & Nov
        festive_mult = 1.12 if month == 10 else (1.15 if month == 11 else 1.0)
        final_amount = base_price * cust_mult_map[cust] * festive_mult
        amounts[idx] = round(max(final_amount, 99.0), 2)

    df = pd.DataFrame(
        {
            "order_id": [f"ORD-2025-{i:05d}" for i in range(1, BASE_ORDERS + 1)],
            "order_date": pd.to_datetime(sampled_dates).strftime("%Y-%m-%d"),
            "customer_id": sampled_customers,
            "category": sampled_categories,
            "city": sampled_cities,
            "payment_method": sampled_payments,
            "amount": amounts,
        }
    )

    # 4. Inject realistic missing values across a few columns
    # Choose critical missing rows from customers with >= 2 orders so all 600 remain active after cleaning
    cust_counts = df["customer_id"].value_counts()
    multi_order_idx = df.index[df["customer_id"].map(cust_counts) >= 2]

    missing_amount_idx = rng.choice(multi_order_idx, size=12, replace=False)
    remaining_multi = multi_order_idx.difference(missing_amount_idx)

    missing_cat_idx = rng.choice(remaining_multi, size=6, replace=False)
    remaining_idx = df.index.difference(missing_amount_idx).difference(missing_cat_idx)

    missing_city_idx = rng.choice(remaining_idx, size=18, replace=False)
    remaining_idx = remaining_idx.difference(missing_city_idx)

    missing_pay_idx = rng.choice(remaining_idx, size=14, replace=False)

    df.loc[missing_amount_idx, "amount"] = np.nan
    df.loc[missing_cat_idx, "category"] = np.nan
    df.loc[missing_city_idx, "city"] = np.nan
    df.loc[missing_pay_idx, "payment_method"] = np.nan

    # 5. Add 20 exact duplicate rows and shuffle row order
    dup_rows = df.sample(n=20, random_state=seed)
    df_dirty = pd.concat([df, dup_rows], ignore_index=True)
    df_dirty = df_dirty.sample(frac=1.0, random_state=seed).reset_index(drop=True)

    return df_dirty


def main() -> None:
    output_dir = Path(__file__).resolve().parent / "data"
    output_dir.mkdir(parents=True, exist_ok=True)
    output_path = output_dir / "orders.csv"

    orders_df = generate_orders()
    orders_df.to_csv(output_path, index=False)

    print(f"Saved {len(orders_df):,} rows to {output_path}")
    print("Missing values per column:")
    print(orders_df.isna().sum())
    print(f"Exact duplicate rows: {orders_df.duplicated().sum()}")


if __name__ == "__main__":
    main()
