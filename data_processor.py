import pandas as pd
import numpy as np
from ..models.schemas import KPIMetrics, RevenueByChannel, SalesTrend, DashboardResponse


COMMISSION_RATES = {
    "Zomato": 0.25,
    "Swiggy": 0.28,
    "Direct Online": 0.05,
    "Dine-in": 0.0,
}

SEAT_COUNT = 40
OPERATING_HOURS = 12
FIXED_COSTS_MONTHLY = 150000


def process_csv(df: pd.DataFrame) -> DashboardResponse:
    """Process uploaded CSV/Excel data and return dashboard metrics."""

    # Normalize column names
    df.columns = df.columns.str.strip().str.lower().str.replace(" ", "_")

    # Parse date
    df["date"] = pd.to_datetime(df["date"], dayfirst=True, errors="coerce")
    df["month"] = df["date"].dt.to_period("M")
    df["month_name"] = df["date"].dt.strftime("%b")

    # Ensure numeric columns
    df["total_bill"] = pd.to_numeric(df["total_bill"], errors="coerce").fillna(0)
    df["order_value"] = pd.to_numeric(df["order_value"], errors="coerce").fillna(0)
    df["food_cost"] = pd.to_numeric(df["food_cost"], errors="coerce").fillna(0)
    df["discount"] = pd.to_numeric(df["discount"], errors="coerce").fillna(0)
    df["quantity"] = pd.to_numeric(df["quantity"], errors="coerce").fillna(1)

    # --- KPI Calculations ---
    total_revenue = float(df["total_bill"].sum())
    total_orders = int(df["order_id"].nunique())
    avg_order_value = total_revenue / total_orders if total_orders > 0 else 0

    # Commission per channel
    df["commission_rate"] = df["order_channel"].map(COMMISSION_RATES).fillna(0.0)
    # Compute commission per order row based on total_bill
    df["commission"] = df["total_bill"] * df["commission_rate"]
    platform_commission = float(df["commission"].sum())

    net_revenue = total_revenue - platform_commission

    # Food cost
    total_food_cost = float(df["food_cost"].sum())
    food_cost_percent = (total_food_cost / total_revenue * 100) if total_revenue > 0 else 0
    gross_profit_margin = ((total_revenue - total_food_cost) / total_revenue * 100) if total_revenue > 0 else 0

    # RevPASH: Revenue per available seat hour
    num_days = max((df["date"].max() - df["date"].min()).days, 1)
    total_seat_hours = SEAT_COUNT * OPERATING_HOURS * num_days
    revpash = total_revenue / total_seat_hours if total_seat_hours > 0 else 0

    # Break-even
    avg_variable_cost_per_order = total_food_cost / total_orders if total_orders > 0 else 0
    contribution_per_order = avg_order_value - avg_variable_cost_per_order
    break_even_orders = int(FIXED_COSTS_MONTHLY / contribution_per_order) if contribution_per_order > 0 else 0
    break_even_revenue = break_even_orders * avg_order_value

    # Daily average revenue
    daily_avg_revenue = total_revenue / num_days if num_days > 0 else 0

    # Best category
    category_revenue = df.groupby("category")["total_bill"].sum()
    best_category = str(category_revenue.idxmax()) if not category_revenue.empty else "N/A"
    best_category_revenue = float(category_revenue.max()) if not category_revenue.empty else 0

    # Dine-in vs Online
    dine_in_revenue = float(df[df["order_channel"] == "Dine-in"]["total_bill"].sum())
    online_revenue = total_revenue - dine_in_revenue
    dine_in_percent = (dine_in_revenue / total_revenue * 100) if total_revenue > 0 else 0
    online_percent = 100 - dine_in_percent

    # Repeat customer rate
    customer_order_counts = df.groupby("customer_phone")["order_id"].nunique()
    repeat_customers = int((customer_order_counts > 1).sum())
    total_customers = int(customer_order_counts.shape[0])
    repeat_customer_rate = (repeat_customers / total_customers * 100) if total_customers > 0 else 0

    # Growth metrics (compare last month vs previous month)
    monthly_revenue = df.groupby("month")["total_bill"].sum().sort_index()
    monthly_orders = df.groupby("month")["order_id"].nunique().sort_index()
    monthly_aov = (monthly_revenue / monthly_orders).sort_index()

    if len(monthly_revenue) >= 2:
        revenue_growth = float(
            (monthly_revenue.iloc[-1] - monthly_revenue.iloc[-2]) / monthly_revenue.iloc[-2] * 100
        )
        orders_growth = float(
            (monthly_orders.iloc[-1] - monthly_orders.iloc[-2]) / monthly_orders.iloc[-2] * 100
        )
        aov_growth = float(
            (monthly_aov.iloc[-1] - monthly_aov.iloc[-2]) / monthly_aov.iloc[-2] * 100
        )
    else:
        revenue_growth = 0.0
        orders_growth = 0.0
        aov_growth = 0.0

    kpi = KPIMetrics(
        total_revenue=round(total_revenue, 2),
        net_revenue=round(net_revenue, 2),
        total_orders=total_orders,
        avg_order_value=round(avg_order_value, 2),
        revenue_growth=round(revenue_growth, 1),
        orders_growth=round(orders_growth, 1),
        aov_growth=round(aov_growth, 1),
        gross_profit_margin=round(gross_profit_margin, 1),
        food_cost_percent=round(food_cost_percent, 1),
        revpash=round(revpash, 2),
        break_even_orders=break_even_orders,
        break_even_revenue=round(break_even_revenue, 2),
        platform_commission=round(platform_commission, 2),
        daily_avg_revenue=round(daily_avg_revenue, 2),
        best_category=best_category,
        best_category_revenue=round(best_category_revenue, 2),
        dine_in_percent=round(dine_in_percent, 1),
        online_percent=round(online_percent, 1),
        repeat_customer_rate=round(repeat_customer_rate, 1),
    )

    # --- Revenue by Channel ---
    channel_revenue = df.groupby("order_channel")["total_bill"].sum().reset_index()
    revenue_by_channel = [
        RevenueByChannel(channel=row["order_channel"], revenue=round(float(row["total_bill"]), 2))
        for _, row in channel_revenue.iterrows()
    ]

    # --- Sales Trend (monthly) ---
    month_order = []
    for period in monthly_revenue.index:
        month_order.append(period)

    sales_trend = [
        SalesTrend(
            month=period.strftime("%b"),
            revenue=round(float(monthly_revenue[period]), 2),
        )
        for period in month_order
    ]

    return DashboardResponse(
        kpi=kpi,
        revenue_by_channel=revenue_by_channel,
        sales_trend=sales_trend,
    )
