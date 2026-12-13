import pandas as pd
import streamlit as st


def format_currency(value):
    """Format values as Brazilian Real."""

    if value is None or pd.isna(value):
        return "N/A"

    return f"R$ {float(value):,.2f}"


def format_number(value):
    """Format numerical values with commas."""

    if value is None or pd.isna(value):
        return "N/A"

    return f"{int(value):,}"


def format_rating(value):
    """Format customer review scores."""

    if value is None or pd.isna(value):
        return "N/A"

    return f"{float(value):.2f} / 5.00"


def render_kpi_cards(kpi_data):
    """Display six business overview KPI cards."""

    if kpi_data.empty:
        st.warning("No KPI data available.")
        return

    data = kpi_data.iloc[0]

    kpis = [
        ("Total Revenue", format_currency(data["total_revenue"])),
        ("Total Orders", format_number(data["total_orders"])),
        ("Total Customers", format_number(data["total_customers"])),
        ("Total Sellers", format_number(data["total_sellers"])),
        ("Average Order Value", format_currency(data["average_order_value"])),
        ("Average Review Score", format_rating(data["average_review_score"]))
    ]

    columns = st.columns(3)

    for index, (label, value) in enumerate(kpis):
        with columns[index % 3]:
            st.metric(label=label, value=value)
