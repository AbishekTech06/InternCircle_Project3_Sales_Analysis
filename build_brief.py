"""
Generate the one-page executive summary PDF: `business_brief.pdf`.

All metrics are computed directly from `data/orders.csv` using the exact same
cleaning rules as `sales_analysis.ipynb`, guaranteeing 100% numeric consistency.
"""

from pathlib import Path
import numpy as np
import pandas as pd
from reportlab.lib import colors
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import ParagraphStyle, getSampleStyleSheet
from reportlab.lib.units import mm
from reportlab.platypus import (
    HRFlowable,
    Paragraph,
    SimpleDocTemplate,
    Spacer,
    Table,
    TableStyle,
)


def compute_metrics(csv_path: Path) -> dict:
    """Load, clean, and summarize orders exactly as done in sales_analysis.ipynb."""
    raw_df = pd.read_csv(csv_path)
    raw_rows = len(raw_df)

    df = raw_df.drop_duplicates().copy()
    dups_removed = raw_rows - len(df)

    before_drop = len(df)
    df = df.dropna(subset=["amount", "category"])
    missing_dropped = before_drop - len(df)

    df["city"] = df["city"].fillna("Unknown")
    df["payment_method"] = df["payment_method"].fillna(df["payment_method"].mode()[0])
    df["order_date"] = pd.to_datetime(df["order_date"])
    df["month"] = df["order_date"].dt.month
    df["month_name"] = df["order_date"].dt.strftime("%b")
    df["month_full"] = df["order_date"].dt.strftime("%B")

    total_orders = len(df)
    total_revenue = df["amount"].sum()
    aov = df["amount"].mean()
    n_customers = df["customer_id"].nunique()

    # Monthly metrics
    monthly = (
        df.groupby(["month", "month_name", "month_full"], as_index=False)
        .agg(revenue=("amount", "sum"), orders=("order_id", "count"))
        .sort_values("month")
        .reset_index(drop=True)
    )
    best_row = monthly.loc[monthly["revenue"].idxmax()]
    worst_row = monthly.loc[monthly["revenue"].idxmin()]
    oct_nov_rev = monthly.loc[monthly["month"].isin([10, 11]), "revenue"].sum()
    oct_nov_share = (oct_nov_rev / total_revenue) * 100
    best_vs_worst_ratio = best_row["revenue"] / worst_row["revenue"]

    # Category metrics
    by_cat = (
        df.groupby("category")["amount"]
        .agg(total_revenue="sum", avg_order_value="mean", order_count="count")
        .sort_values("total_revenue", ascending=False)
    )
    by_cat["rev_share"] = (by_cat["total_revenue"] / total_revenue) * 100
    by_cat["order_share"] = (by_cat["order_count"] / total_orders) * 100

    top_rev_cat = by_cat.index[0]
    second_rev_cat = by_cat.index[1]
    top_vol_cat = by_cat["order_count"].idxmax()

    # Customer spend & Pareto metrics
    cust_spend = (
        df.groupby("customer_id", as_index=False)
        .agg(total_spend=("amount", "sum"), order_count=("order_id", "count"))
        .sort_values("total_spend", ascending=False)
        .reset_index(drop=True)
    )
    top_10_n = int(np.ceil(n_customers * 0.10))
    top_20_n = int(np.ceil(n_customers * 0.20))
    top_10_rev = cust_spend.head(top_10_n)["total_spend"].sum()
    top_20_rev = cust_spend.head(top_20_n)["total_spend"].sum()
    top_10_share = (top_10_rev / total_revenue) * 100
    top_20_share = (top_20_rev / total_revenue) * 100

    vip_avg_spend = cust_spend.head(top_10_n)["total_spend"].mean()
    vip_avg_orders = cust_spend.head(top_10_n)["order_count"].mean()

    bottom_50_n = n_customers - int(np.ceil(n_customers * 0.50))
    bottom_50 = cust_spend.tail(bottom_50_n)
    bottom_50_share = (bottom_50["total_spend"].sum() / total_revenue) * 100
    bottom_50_avg_orders = bottom_50["order_count"].mean()

    return {
        "raw_rows": raw_rows,
        "dups_removed": dups_removed,
        "missing_dropped": missing_dropped,
        "total_orders": total_orders,
        "total_revenue": total_revenue,
        "total_revenue_lakhs": total_revenue / 1e5,
        "aov": aov,
        "n_customers": n_customers,
        "best_month": best_row["month_full"],
        "best_month_lakhs": best_row["revenue"] / 1e5,
        "best_month_orders": int(best_row["orders"]),
        "worst_month": worst_row["month_full"],
        "worst_month_lakhs": worst_row["revenue"] / 1e5,
        "worst_month_orders": int(worst_row["orders"]),
        "oct_nov_lakhs": oct_nov_rev / 1e5,
        "oct_nov_share": oct_nov_share,
        "best_vs_worst_ratio": best_vs_worst_ratio,
        "top_rev_cat": top_rev_cat,
        "top_rev_cat_lakhs": by_cat.loc[top_rev_cat, "total_revenue"] / 1e5,
        "top_rev_cat_share": by_cat.loc[top_rev_cat, "rev_share"],
        "top_rev_cat_aov": by_cat.loc[top_rev_cat, "avg_order_value"],
        "second_rev_cat": second_rev_cat,
        "second_rev_cat_share": by_cat.loc[second_rev_cat, "rev_share"],
        "top_vol_cat": top_vol_cat,
        "top_vol_cat_orders": int(by_cat.loc[top_vol_cat, "order_count"]),
        "top_vol_cat_share": by_cat.loc[top_vol_cat, "order_share"],
        "top_10_n": top_10_n,
        "top_10_share": top_10_share,
        "top_20_n": top_20_n,
        "top_20_share": top_20_share,
        "vip_avg_spend": vip_avg_spend,
        "vip_avg_orders": vip_avg_orders,
        "bottom_50_share": bottom_50_share,
        "bottom_50_avg_orders": bottom_50_avg_orders,
    }


def build_pdf(metrics: dict, output_path: Path) -> None:
    """Create a clean, one-page business brief PDF."""
    doc = SimpleDocTemplate(
        str(output_path),
        pagesize=A4,
        leftMargin=16 * mm,
        rightMargin=16 * mm,
        topMargin=13 * mm,
        bottomMargin=12 * mm,
    )

    styles = getSampleStyleSheet()
    navy = colors.HexColor("#163A5F")
    accent = colors.HexColor("#2B7BBA")
    light_bg = colors.HexColor("#F2F6FA")
    border_col = colors.HexColor("#D0DCE8")
    text_dark = colors.HexColor("#1F2933")
    text_muted = colors.HexColor("#52606D")

    title_style = ParagraphStyle(
        "BriefTitle",
        parent=styles["Heading1"],
        fontName="Helvetica-Bold",
        fontSize=17,
        leading=21,
        textColor=navy,
        spaceAfter=2,
    )
    subtitle_style = ParagraphStyle(
        "BriefSubtitle",
        parent=styles["Normal"],
        fontName="Helvetica",
        fontSize=9.2,
        leading=12,
        textColor=text_muted,
        spaceAfter=6,
    )
    heading_style = ParagraphStyle(
        "SectionHeading",
        parent=styles["Heading2"],
        fontName="Helvetica-Bold",
        fontSize=11.5,
        leading=14,
        textColor=navy,
        spaceBefore=7,
        spaceAfter=3,
    )
    body_style = ParagraphStyle(
        "BodyTextClean",
        parent=styles["Normal"],
        fontName="Helvetica",
        fontSize=9.3,
        leading=13.2,
        textColor=text_dark,
        spaceAfter=3.5,
    )
    bullet_style = ParagraphStyle(
        "BulletClean",
        parent=body_style,
        leftIndent=12,
        firstLineIndent=-8,
        spaceAfter=3.5,
    )
    kpi_label_style = ParagraphStyle(
        "KpiLabel",
        parent=styles["Normal"],
        fontName="Helvetica",
        fontSize=7.8,
        leading=10,
        alignment=1,
        textColor=text_muted,
    )
    kpi_val_style = ParagraphStyle(
        "KpiVal",
        parent=styles["Normal"],
        fontName="Helvetica-Bold",
        fontSize=12,
        leading=15,
        alignment=1,
        textColor=navy,
    )
    footer_style = ParagraphStyle(
        "FooterNote",
        parent=styles["Normal"],
        fontName="Helvetica-Oblique",
        fontSize=7.8,
        leading=10,
        textColor=text_muted,
        spaceBefore=5,
    )

    story = []

    # Header
    story.append(Paragraph("2025 E-Commerce Sales & Customer Brief", title_style))
    story.append(
        Paragraph(
            "One-Page Management Summary | Indian E-Commerce Operations (Amounts in INR)",
            subtitle_style,
        )
    )
    story.append(HRFlowable(width="100%", thickness=1.4, color=accent, spaceAfter=6))

    # KPI Summary Strip
    kpi_data = [
        [
            Paragraph("TOTAL 2025 REVENUE", kpi_label_style),
            Paragraph("CLEAN ORDERS", kpi_label_style),
            Paragraph("AVG ORDER VALUE", kpi_label_style),
            Paragraph("TOP 10% CUST. SHARE", kpi_label_style),
        ],
        [
            Paragraph(f"INR {metrics['total_revenue_lakhs']:.2f} L", kpi_val_style),
            Paragraph(f"{metrics['total_orders']:,}", kpi_val_style),
            Paragraph(f"INR {metrics['aov']:,.0f}", kpi_val_style),
            Paragraph(f"{metrics['top_10_share']:.1f}%", kpi_val_style),
        ],
    ]
    kpi_table = Table(kpi_data, colWidths=[44.5 * mm] * 4)
    kpi_table.setStyle(
        TableStyle(
            [
                ("BACKGROUND", (0, 0), (-1, -1), light_bg),
                ("BOX", (0, 0), (-1, -1), 0.7, border_col),
                ("INNERGRID", (0, 0), (-1, -1), 0.5, border_col),
                ("TOPPADDING", (0, 0), (-1, -1), 5),
                ("BOTTOMPADDING", (0, 0), (-1, -1), 5),
            ]
        )
    )
    story.append(kpi_table)

    # 1. Context
    story.append(Paragraph("Context", heading_style))
    story.append(
        Paragraph(
            f"This brief summarizes full-year 2025 sales performance across {metrics['n_customers']} customers "
            f"and 5 product categories. Starting from {metrics['raw_rows']:,} raw records, we removed "
            f"{metrics['dups_removed']} duplicate rows and {metrics['missing_dropped']} incomplete records missing "
            f"order value or category, leaving <b>{metrics['total_orders']:,} clean orders</b> totaling "
            f"<b>INR {metrics['total_revenue_lakhs']:.2f} Lakhs</b> (INR {metrics['total_revenue']:,.0f}). "
            f"<i>Note: The dataset is simulated for analytical demonstration using realistic Indian seasonal and "
            f"customer spending assumptions.</i>",
            body_style,
        )
    )

    # 2. Key findings
    story.append(Paragraph("Key findings", heading_style))
    findings = [
        (
            f"• <b>Sharp Q4 Festive Surge:</b> <b>{metrics['best_month']}</b> was the strongest month "
            f"(<b>INR {metrics['best_month_lakhs']:.2f} L</b>, {metrics['best_month_orders']} orders), earning "
            f"<b>{metrics['best_vs_worst_ratio']:.1f}x</b> more than the quietest month, "
            f"<b>{metrics['worst_month']}</b> (<b>INR {metrics['worst_month_lakhs']:.2f} L</b>, "
            f"{metrics['worst_month_orders']} orders). Together, October and November delivered "
            f"<b>{metrics['oct_nov_share']:.1f}%</b> (INR {metrics['oct_nov_lakhs']:.2f} L) of annual revenue."
        ),
        (
            f"• <b>Electronics Drives Revenue; Fashion Drives Traffic:</b> <b>{metrics['top_rev_cat']}</b> "
            f"generated <b>{metrics['top_rev_cat_share']:.1f}%</b> of all revenue "
            f"(<b>INR {metrics['top_rev_cat_lakhs']:.2f} L</b>) thanks to a high average order value of "
            f"<b>INR {metrics['top_rev_cat_aov']:,.0f}</b>, followed by {metrics['second_rev_cat']} "
            f"({metrics['second_rev_cat_share']:.1f}%). Meanwhile, <b>{metrics['top_vol_cat']}</b> led in "
            f"order volume with <b>{metrics['top_vol_cat_orders']:,} orders</b> "
            f"({metrics['top_vol_cat_share']:.1f}% of all orders)."
        ),
        (
            f"• <b>Strong Pareto Concentration (80/20 Check):</b> Our top <b>10%</b> of customers "
            f"({metrics['top_10_n']} VIP buyers) contributed <b>{metrics['top_10_share']:.1f}%</b> of total "
            f"revenue (averaging INR {metrics['vip_avg_spend']:,.0f} across {metrics['vip_avg_orders']:.1f} orders "
            f"each), and the top <b>20%</b> ({metrics['top_20_n']} customers) brought "
            f"<b>{metrics['top_20_share']:.1f}%</b>. By contrast, the bottom 50% of customers generated only "
            f"<b>{metrics['bottom_50_share']:.1f}%</b> of revenue ({metrics['bottom_50_avg_orders']:.1f} orders/year)."
        ),
    ]
    for item in findings:
        story.append(Paragraph(item, bullet_style))

    # 3. Recommendations
    story.append(Paragraph("Recommendations", heading_style))
    recs = [
        (
            f"• <b>1. Launch a VIP Retention Program for the Top 10%:</b> Offer early festive access, free express "
            f"delivery, and priority support to the top <b>{metrics['top_10_n']} customers</b> who generate "
            f"<b>{metrics['top_10_share']:.1f}%</b> of revenue (INR {metrics['vip_avg_spend']:,.0f}/year each). "
            f"Retaining 90%+ of this group protects over 40% of annual sales."
        ),
        (
            f"• <b>2. Plan Inventory & Ads Around the Oct–Nov Peak and {metrics['worst_month']} Dip:</b> "
            f"Lock in Electronics and Home & Kitchen stock by August to support the <b>{metrics['oct_nov_share']:.1f}%</b> "
            f"Oct–Nov revenue surge, and run targeted off-season clearance bundles in <b>{metrics['worst_month']}</b> "
            f"(currently INR {metrics['worst_month_lakhs']:.2f} L) to lift slow-month cash flow."
        ),
        (
            f"• <b>3. Cross-Sell High-Margin Categories to {metrics['top_vol_cat']} Shoppers:</b> Use checkout "
            f"recommendations and post-purchase coupons to convert frequent <b>{metrics['top_vol_cat']}</b> buyers "
            f"({metrics['top_vol_cat_orders']:,} orders) into higher-ticket <b>{metrics['top_rev_cat']}</b> "
            f"(AOV INR {metrics['top_rev_cat_aov']:,.0f}) and {metrics['second_rev_cat']} purchases, lifting "
            f"repeat order value among the bottom 50% segment."
        ),
    ]
    for item in recs:
        story.append(Paragraph(item, bullet_style))

    # 4. Next steps
    story.append(Paragraph("Next steps", heading_style))
    next_steps = [
        (
            f"• <b>Weeks 1–2 (CRM & Merchandising):</b> Tag the top {metrics['top_20_n']} customers (top 20%, "
            f"{metrics['top_20_share']:.1f}% of revenue) in the CRM and build a simple loyalty tier pilot."
        ),
        (
            f"• <b>Month 1 (Off-Peak Campaign Test):</b> Launch a targeted mid-quarter promotion aimed at raising "
            f"repeat orders among the bottom 50% segment (currently {metrics['bottom_50_avg_orders']:.1f} orders/year)."
        ),
        (
            "• <b>Quarterly Review:</b> Re-run this analysis on Q1 2026 live order data to verify whether the "
            "simulated seasonal and loyalty patterns hold with actual customer transactions."
        ),
    ]
    for item in next_steps:
        story.append(Paragraph(item, bullet_style))

    story.append(
        Paragraph(
            "Source: Simulated 2025 e-commerce dataset (data/orders.csv) analyzed in sales_analysis.ipynb.",
            footer_style,
        )
    )

    doc.build(story)


def main() -> None:
    base_dir = Path(__file__).resolve().parent
    csv_path = base_dir / "data" / "orders.csv"
    pdf_path = base_dir / "business_brief.pdf"

    metrics = compute_metrics(csv_path)
    build_pdf(metrics, pdf_path)
    print(f"Generated {pdf_path} successfully.")


if __name__ == "__main__":
    main()
