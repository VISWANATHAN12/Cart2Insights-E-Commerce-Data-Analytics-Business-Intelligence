import streamlit as st
import plotly.express as px
import pandas as pd

from database import test_connection
from queries import (
    get_business_kpis,
    get_order_status_counts,
    get_monthly_revenue,
    get_category_revenue,
    get_top_selling_products,
    get_state_sales_revenue,
    get_customer_distribution,
    get_customer_spending,
    get_new_vs_repeat_customers,
    get_top_customers,
    get_top_sellers,
    get_seller_revenue,
    get_category_performance,
    get_product_performance,
    get_seller_ratings,
    get_average_delivery_time,
    get_delivery_status_counts,
    get_delivery_by_location,
    get_delivery_delay_vs_review,
    get_review_score_distribution,
    get_reviews_by_category,
    get_rating_vs_delivery_performance
)
from utils import render_kpi_cards


# -----------------------------------------
# PAGE CONFIGURATION
# -----------------------------------------

st.set_page_config(
    page_title="Cart2Insights",
    page_icon="🛒",
    layout="wide"
)


# -----------------------------------------
# SIDEBAR NAVIGATION
# -----------------------------------------

st.sidebar.title("🛒 Cart2Insights")
st.sidebar.caption("Decoding E-Commerce Performance")

st.sidebar.markdown("---")
st.sidebar.subheader("Navigate Dashboard")

sections = [
    "1. Business Overview",
    "2. Sales Analysis",
    "3. Customer Analysis",
    "4. Seller & Product Analysis",
    "5. Delivery Analysis",
    "6. Customer Experience",
    "7. Business Insights"
]

selected_section = st.sidebar.selectbox(
    "Select Dashboard Section",
    sections
)


# -----------------------------------------
# DATABASE CONNECTION STATUS
# -----------------------------------------

try:
    test_connection()
    database_connected = True
except Exception as error:
    database_connected = False
    st.error(f"MySQL Connection Error: {error}")


# -----------------------------------------
# 1. BUSINESS OVERVIEW
# -----------------------------------------

if selected_section == "1. Business Overview":

    st.title("Cart2Insights — 1. Business Overview")

    st.markdown(
        "A comprehensive overview of e-commerce business performance."
    )

    if database_connected:

        try:
            # Retrieve KPI information
            kpi_data = get_business_kpis()

            # Display six KPI cards
            render_kpi_cards(kpi_data)

            st.markdown("---")

            # Retrieve order status information
            status_data = get_order_status_counts()

            st.subheader("Order Volume by Status")

            # Interactive bar chart
            fig = px.bar(
                status_data,
                x="order_status",
                y="order_count",
                text="order_count",
                title="Order Volume by Status",
                labels={
                    "order_status": "Order Status",
                    "order_count": "Number of Orders"
                },
                color="order_status",
                template="plotly_white"
            )

            fig.update_traces(
                textposition="outside"
            )

            fig.update_layout(
                showlegend=False,
                xaxis_title="Order Status",
                yaxis_title="Number of Orders",
                title_x=0.5
            )

            st.plotly_chart(
                fig,
                use_container_width=True
            )

            # Display order status table
            with st.expander("View Order Status Data"):
                st.dataframe(
                    status_data,
                    use_container_width=True
                )

        except Exception as error:
            st.error(f"Dashboard Error: {error}")


elif selected_section == "2. Sales Analysis":

    st.title("Cart2Insights — 2. Sales Analysis")

    st.markdown(
        "Analyze monthly revenue, product categories, "
        "top-selling products and geographical sales performance."
    )

    if database_connected:

        try:
            # Retrieve SQL results
            monthly_df = get_monthly_revenue()
            category_df = get_category_revenue()
            products_df = get_top_selling_products()
            state_df = get_state_sales_revenue()

            # Convert monetary columns to numeric values
            monthly_df["monthly_revenue"] = pd.to_numeric(
                monthly_df["monthly_revenue"]
            )

            category_df["total_revenue"] = pd.to_numeric(
                category_df["total_revenue"]
            )

            products_df["total_revenue"] = pd.to_numeric(
                products_df["total_revenue"]
            )

            state_df["total_revenue"] = pd.to_numeric(
                state_df["total_revenue"]
            )

            # --------------------------------
            # MONTHLY REVENUE TREND
            # --------------------------------

            st.subheader("Monthly Revenue Trend (R$)")

            fig_monthly = px.line(
                monthly_df,
                x="sales_month",
                y="monthly_revenue",
                markers=True,
                title="Monthly Revenue Trend",
                labels={
                    "sales_month": "Month",
                    "monthly_revenue": "Revenue (R$)"
                },
                template="plotly_white"
            )

            fig_monthly.update_layout(
                title_x=0.5,
                hovermode="x unified"
            )

            st.plotly_chart(
                fig_monthly,
                use_container_width=True
            )

            # --------------------------------
            # CATEGORY AND STATE ANALYSIS
            # --------------------------------

            col1, col2 = st.columns(2)

            with col1:

                st.subheader("Top 10 Categories by Revenue (R$)")

                fig_category = px.bar(
                    category_df.sort_values("total_revenue"),
                    x="total_revenue",
                    y="product_category",
                    orientation="h",
                    labels={
                        "total_revenue": "Revenue (R$)",
                        "product_category": "Product Category"
                    },
                    template="plotly_white"
                )

                st.plotly_chart(
                    fig_category,
                    use_container_width=True
                )

            with col2:

                st.subheader("Top 10 States by Sales Revenue (R$)")

                fig_state = px.bar(
                    state_df.sort_values("total_revenue"),
                    x="customer_state",
                    y="total_revenue",
                    labels={
                        "customer_state": "Customer State",
                        "total_revenue": "Revenue (R$)"
                    },
                    template="plotly_white"
                )

                st.plotly_chart(
                    fig_state,
                    use_container_width=True
                )

            # --------------------------------
            # TOP-SELLING PRODUCTS
            # --------------------------------

            st.subheader("Top 10 Selling Products")

            fig_products = px.bar(
                products_df.sort_values("order_item_count"),
                x="order_item_count",
                y="product_id",
                orientation="h",
                color="order_item_count",
                labels={
                    "order_item_count": "Number of Items Sold",
                    "product_id": "Product ID"
                },
                template="plotly_white"
            )

            st.plotly_chart(
                fig_products,
                use_container_width=True
            )

            # --------------------------------
            # DATA TABLES
            # --------------------------------

            with st.expander("View Monthly Revenue Data"):
                st.dataframe(monthly_df, use_container_width=True)

            with st.expander("View Category Revenue Data"):
                st.dataframe(category_df, use_container_width=True)

            with st.expander("View Top Selling Products"):
                st.dataframe(products_df, use_container_width=True)

            with st.expander("View State Sales Data"):
                st.dataframe(state_df, use_container_width=True)

        except Exception as error:

            st.error(f"Sales Analysis Error: {error}")


elif selected_section == "3. Customer Analysis":

    st.title("Cart2Insights — 3. Customer Analysis")

    st.markdown(
        "Analyze customer distribution, spending patterns, "
        "repeat purchases and high-value customers."
    )

    if database_connected:

        try:
            # Retrieve customer analysis data
            distribution_df = get_customer_distribution()
            spending_df = get_customer_spending()
            repeat_df = get_new_vs_repeat_customers()
            top_customers_df = get_top_customers()

            # Convert numerical columns
            spending_df["total_spending"] = pd.to_numeric(
                spending_df["total_spending"]
            )

            top_customers_df["total_spending"] = pd.to_numeric(
                top_customers_df["total_spending"]
            )

            # --------------------------------
            # CUSTOMER DISTRIBUTION
            # --------------------------------

            col1, col2 = st.columns(2)

            with col1:

                st.subheader("Top 10 States by Unique Customers")

                fig_distribution = px.bar(
                    distribution_df.sort_values(
                        "unique_customers"
                    ),
                    x="unique_customers",
                    y="customer_state",
                    orientation="h",
                    labels={
                        "customer_state": "Customer State",
                        "unique_customers": "Unique Customers"
                    },
                    template="plotly_white"
                )

                st.plotly_chart(
                    fig_distribution,
                    use_container_width=True
                )

            # --------------------------------
            # NEW VS REPEAT CUSTOMERS
            # --------------------------------

            with col2:

                st.subheader("New vs Repeat Customers")

                fig_repeat = px.pie(
                    repeat_df,
                    names="customer_type",
                    values="customer_count",
                    hole=0.55,
                    template="plotly_white"
                )

                fig_repeat.update_traces(
                    textposition="inside",
                    textinfo="percent+label"
                )

                st.plotly_chart(
                    fig_repeat,
                    use_container_width=True
                )

            # --------------------------------
            # CUSTOMER SPENDING ANALYSIS
            # --------------------------------

            st.subheader("Customer Spending Distribution (R$)")

            fig_spending = px.histogram(
                spending_df,
                x="total_spending",
                nbins=50,
                labels={
                    "total_spending": "Total Customer Spending (R$)",
                    "count": "Number of Customers"
                },
                template="plotly_white"
            )

            fig_spending.update_layout(
                title="Distribution of Total Customer Spending",
                title_x=0.5,
                bargap=0.08
            )

            st.plotly_chart(
                fig_spending,
                use_container_width=True
            )

            # --------------------------------
            # TOP 10 CUSTOMERS
            # --------------------------------

            st.subheader("Top 10 Customers by Total Spending")

            fig_top_customers = px.bar(
                top_customers_df.sort_values("total_spending"),
                x="total_spending",
                y="customer_unique_id",
                orientation="h",
                labels={
                    "customer_unique_id": "Customer ID",
                    "total_spending": "Total Spending (R$)"
                },
                template="plotly_white"
            )

            st.plotly_chart(
                fig_top_customers,
                use_container_width=True
            )

            # --------------------------------
            # CUSTOMER DATA TABLES
            # --------------------------------

            with st.expander("View Customer Distribution Data"):
                st.dataframe(
                    distribution_df,
                    use_container_width=True
                )

            with st.expander("View New vs Repeat Customer Data"):
                st.dataframe(
                    repeat_df,
                    use_container_width=True
                )

            with st.expander("View Customer Spending Data"):
                st.dataframe(
                    spending_df.head(100),
                    use_container_width=True
                )

            with st.expander("View Top 10 Customer Data"):
                st.dataframe(
                    top_customers_df,
                    use_container_width=True
                )

        except Exception as error:

            st.error(f"Customer Analysis Error: {error}")

elif selected_section == "4. Seller & Product Analysis":

    st.title("Cart2Insights — 4. Seller & Product Analysis")

    st.markdown(
        "Analyze top sellers, seller revenue, "
        "product performance and seller ratings."
    )

    if database_connected:

        try:
            # Retrieve SQL results
            top_sellers_df = get_top_sellers()
            seller_revenue_df = get_seller_revenue()
            category_performance_df = get_category_performance()
            product_performance_df = get_product_performance()
            seller_ratings_df = get_seller_ratings()

            # Convert numerical columns
            numeric_columns = {
                "total_orders": top_sellers_df,
                "items_sold": top_sellers_df,
                "seller_revenue": top_sellers_df,
                "total_revenue": seller_revenue_df,
                "items_sold_category": category_performance_df,
                "total_revenue_category": category_performance_df,
                "items_sold_product": product_performance_df,
                "total_revenue_product": product_performance_df,
                "average_rating": seller_ratings_df
            }

            for column, dataframe in numeric_columns.items():
                actual_column = column

                if column == "items_sold_category":
                    actual_column = "items_sold"
                elif column == "total_revenue_category":
                    actual_column = "total_revenue"
                elif column == "items_sold_product":
                    actual_column = "items_sold"
                elif column == "total_revenue_product":
                    actual_column = "total_revenue"

                if actual_column in dataframe.columns:
                    dataframe[actual_column] = pd.to_numeric(
                        dataframe[actual_column],
                        errors="coerce"
                    )

            # --------------------------------
            # TOP SELLERS BY ORDERS
            # --------------------------------

            st.subheader("Top 10 Sellers by Orders")

            fig_top_sellers = px.bar(
                top_sellers_df.sort_values("total_orders"),
                x="total_orders",
                y="seller_id",
                orientation="h",
                color="seller_revenue",
                hover_data=[
                    "seller_state",
                    "items_sold",
                    "seller_revenue"
                ],
                labels={
                    "seller_id": "Seller ID",
                    "total_orders": "Total Orders",
                    "seller_revenue": "Seller Revenue (R$)"
                },
                template="plotly_white"
            )

            st.plotly_chart(
                fig_top_sellers,
                use_container_width=True
            )

            # --------------------------------
            # SELLER REVENUE
            # --------------------------------

            st.subheader("Top 10 Sellers by Revenue (R$)")

            fig_seller_revenue = px.bar(
                seller_revenue_df.sort_values("total_revenue"),
                x="total_revenue",
                y="seller_id",
                orientation="h",
                color="total_revenue",
                hover_data=["seller_state", "total_orders", "items_sold"],
                labels={
                    "seller_id": "Seller ID",
                    "total_revenue": "Revenue (R$)"
                },
                template="plotly_white"
            )

            st.plotly_chart(
                fig_seller_revenue,
                use_container_width=True
            )

            # --------------------------------
            # CATEGORY PERFORMANCE
            # --------------------------------

            col1, col2 = st.columns(2)

            with col1:

                st.subheader("Top 10 Categories by Revenue")

                fig_category = px.bar(
                    category_performance_df.sort_values(
                        "total_revenue"
                    ),
                    x="total_revenue",
                    y="product_category",
                    orientation="h",
                    hover_data=["items_sold", "total_products"],
                    labels={
                        "product_category": "Category",
                        "total_revenue": "Revenue (R$)"
                    },
                    template="plotly_white"
                )

                st.plotly_chart(
                    fig_category,
                    use_container_width=True
                )

            # --------------------------------
            # PRODUCT PERFORMANCE
            # --------------------------------

            with col2:

                st.subheader("Top 10 Products by Items Sold")

                fig_products = px.bar(
                    product_performance_df.sort_values("items_sold"),
                    x="items_sold",
                    y="product_id",
                    orientation="h",
                    hover_data=[
                        "product_category",
                        "total_orders",
                        "total_revenue"
                    ],
                    labels={
                        "product_id": "Product ID",
                        "items_sold": "Items Sold"
                    },
                    template="plotly_white"
                )

                st.plotly_chart(
                    fig_products,
                    use_container_width=True
                )

            # --------------------------------
            # SELLER RATINGS
            # --------------------------------

            st.subheader("Top 10 Sellers by Average Rating")

            if not seller_ratings_df.empty:

                fig_ratings = px.bar(
                    seller_ratings_df.sort_values("average_rating"),
                    x="average_rating",
                    y="seller_id",
                    orientation="h",
                    color="average_rating",
                    hover_data=[
                        "seller_state",
                        "reviewed_orders"
                    ],
                    labels={
                        "seller_id": "Seller ID",
                        "average_rating": "Average Rating"
                    },
                    range_x=[0, 5],
                    template="plotly_white"
                )

                st.plotly_chart(
                    fig_ratings,
                    use_container_width=True
                )

            else:
                st.info("No sellers meet the rating data requirements.")

            # --------------------------------
            # DATA TABLES
            # --------------------------------

            with st.expander("View Top Sellers Data"):
                st.dataframe(
                    top_sellers_df,
                    use_container_width=True
                )

            with st.expander("View Seller Revenue Data"):
                st.dataframe(
                    seller_revenue_df,
                    use_container_width=True
                )

            with st.expander("View Category Performance Data"):
                st.dataframe(
                    category_performance_df,
                    use_container_width=True
                )

            with st.expander("View Product Performance Data"):
                st.dataframe(
                    product_performance_df,
                    use_container_width=True
                )

            with st.expander("View Seller Ratings Data"):
                st.dataframe(
                    seller_ratings_df,
                    use_container_width=True
                )

        except Exception as error:
            st.error(f"Seller & Product Analysis Error: {error}")

elif selected_section == "5. Delivery Analysis":

    st.title("Cart2Insights — 5. Delivery Analysis")

    st.markdown(
        "Analyze delivery time, delivery performance, "
        "geographical performance and customer satisfaction."
    )

    if database_connected:

        try:
            # Retrieve SQL results
            delivery_kpi_df = get_average_delivery_time()
            delivery_status_df = get_delivery_status_counts()
            delivery_location_df = get_delivery_by_location()
            delay_review_df = get_delivery_delay_vs_review()

            # Convert numerical columns
            numeric_columns = {
                "average_delivery_days": delivery_kpi_df,
                "order_count": delivery_status_df,
                "average_delivery_days": delivery_location_df,
                "on_time_percentage": delivery_location_df,
                "average_delivery_delay_days": delay_review_df,
                "average_delivery_days": delay_review_df,
                "review_score": delay_review_df,
                "total_orders": delay_review_df
            }

            for column, dataframe in numeric_columns.items():
                if column in dataframe.columns:
                    dataframe[column] = pd.to_numeric(
                        dataframe[column],
                        errors="coerce"
                    )

            # --------------------------------
            # AVERAGE DELIVERY TIME KPI
            # --------------------------------

            st.subheader("Average Delivery Performance")

            if not delivery_kpi_df.empty:

                average_days = delivery_kpi_df[
                    "average_delivery_days"
                ].iloc[0]

                delivered_orders = delivery_kpi_df[
                    "delivered_orders"
                ].iloc[0]

                col1, col2 = st.columns(2)

                with col1:
                    st.metric(
                        "Average Delivery Time",
                        f"{average_days:.2f} Days"
                        if pd.notna(average_days) else "N/A"
                    )

                with col2:
                    st.metric(
                        "Total Delivered Orders",
                        f"{int(delivered_orders):,}"
                    )

            # --------------------------------
            # ON-TIME VS DELAYED ORDERS
            # --------------------------------

            st.subheader("On-Time vs Delayed Orders")

            col1, col2 = st.columns(2)

            with col1:

                fig_status = px.pie(
                    delivery_status_df,
                    names="delivery_status",
                    values="order_count",
                    hole=0.55,
                    title="Delivery Status Distribution",
                    template="plotly_white"
                )

                fig_status.update_traces(
                    textposition="inside",
                    textinfo="percent+label"
                )

                st.plotly_chart(
                    fig_status,
                    use_container_width=True
                )

            with col2:

                st.subheader("Delivery Status Summary")

                st.dataframe(
                    delivery_status_df,
                    use_container_width=True
                )

                if not delivery_status_df.empty:

                    total_deliveries = delivery_status_df[
                        "order_count"
                    ].sum()

                    delayed_count = delivery_status_df.loc[
                        delivery_status_df["delivery_status"] == "Delayed",
                        "order_count"
                    ].sum()

                    delayed_percentage = (
                        delayed_count / total_deliveries * 100
                        if total_deliveries else 0
                    )

                    st.metric(
                        "Delayed Delivery Percentage",
                        f"{delayed_percentage:.2f}%"
                    )

            # --------------------------------
            # DELIVERY PERFORMANCE BY LOCATION
            # --------------------------------

            st.subheader("Delivery Performance by Customer State")

            fig_location = px.bar(
                delivery_location_df.sort_values(
                    "on_time_percentage"
                ),
                x="on_time_percentage",
                y="customer_state",
                orientation="h",
                color="average_delivery_days",
                hover_data=[
                    "total_delivered_orders",
                    "average_delivery_days",
                    "delayed_orders"
                ],
                labels={
                    "customer_state": "Customer State",
                    "on_time_percentage": "On-Time Delivery (%)",
                    "average_delivery_days": "Average Delivery Days"
                },
                title="On-Time Delivery Percentage by State",
                template="plotly_white"
            )

            fig_location.update_layout(title_x=0.5)

            st.plotly_chart(
                fig_location,
                use_container_width=True
            )

            # --------------------------------
            # DELIVERY DELAY VS REVIEW SCORE
            # --------------------------------

            st.subheader("Delivery Delay vs Customer Review Score")

            fig_review = px.line(
                delay_review_df,
                x="review_score",
                y="average_delivery_delay_days",
                markers=True,
                hover_data=[
                    "total_orders",
                    "average_delivery_days",
                    "delayed_orders"
                ],
                labels={
                    "review_score": "Average Review Score",
                    "average_delivery_delay_days": (
                        "Average Difference from Estimated Delivery Date (Days)"
                    )
                },
                title="Average Delivery Delay by Review Score",
                template="plotly_white"
            )

            fig_review.update_layout(
                title_x=0.5,
                xaxis=dict(dtick=1)
            )

            st.plotly_chart(
                fig_review,
                use_container_width=True
            )

            st.caption(
            "Negative values indicate early delivery; "
            "positive values indicate late delivery."
            )

            # --------------------------------
            # DELIVERY DATA TABLES
            # --------------------------------

            with st.expander("View Average Delivery Data"):
                st.dataframe(
                    delivery_kpi_df,
                    use_container_width=True
                )

            with st.expander("View Delivery Status Data"):
                st.dataframe(
                    delivery_status_df,
                    use_container_width=True
                )

            with st.expander("View State-wise Delivery Data"):
                st.dataframe(
                    delivery_location_df,
                    use_container_width=True
                )

            with st.expander("View Delivery Delay vs Review Data"):
                st.dataframe(
                    delay_review_df,
                    use_container_width=True
                )

        except Exception as error:

            st.error(f"Delivery Analysis Error: {error}")

elif selected_section == "6. Customer Experience":

    st.title("Cart2Insights — 6. Customer Experience")

    st.markdown(
        "Analyze customer review distribution, "
        "product category ratings and delivery performance."
    )

    if database_connected:

        try:
            # Retrieve SQL results
            review_df = get_review_score_distribution()
            category_review_df = get_reviews_by_category()
            rating_delivery_df = get_rating_vs_delivery_performance()

            # Convert numerical columns
            review_numeric = [
                "review_score",
                "review_count",
                "review_percentage"
            ]

            for column in review_numeric:
                review_df[column] = pd.to_numeric(
                    review_df[column],
                    errors="coerce"
                )

            category_review_df["average_review_score"] = pd.to_numeric(
                category_review_df["average_review_score"],
                errors="coerce"
            )

            delivery_numeric = [
                "review_score",
                "total_orders",
                "average_delivery_days",
                "average_delivery_delay_days",
                "delayed_orders"
            ]

            for column in delivery_numeric:
                rating_delivery_df[column] = pd.to_numeric(
                    rating_delivery_df[column],
                    errors="coerce"
                )

            # --------------------------------
            # 1. REVIEW SCORE DISTRIBUTION
            # --------------------------------

            st.subheader("Review Score Distribution")

            fig_review = px.bar(
                review_df,
                x="review_score",
                y="review_count",
                text="review_count",
                color="review_score",
                labels={
                    "review_score": "Review Score",
                    "review_count": "Number of Reviews"
                },
                title="Customer Review Score Distribution",
                template="plotly_white"
            )

            fig_review.update_layout(
                title_x=0.5,
                xaxis=dict(dtick=1),
                showlegend=False
            )

            st.plotly_chart(
                fig_review,
                use_container_width=True
            )

            # --------------------------------
            # 2. REVIEWS BY CATEGORY
            # --------------------------------

            st.subheader("Average Review Score by Product Category")

            category_chart_data = (
                category_review_df
                .sort_values("average_review_score")
                .tail(10)
            )

            fig_category = px.bar(
                category_chart_data,
                x="average_review_score",
                y="product_category",
                orientation="h",
                color="average_review_score",
                hover_data=["reviewed_orders"],
                labels={
                    "product_category": "Product Category",
                    "average_review_score": "Average Review Score",
                    "reviewed_orders": "Reviewed Orders"
                },
                title="Top 10 Categories by Average Review Score",
                range_x=[0, 5],
                template="plotly_white"
            )

            fig_category.update_layout(title_x=0.5)

            st.plotly_chart(
                fig_category,
                use_container_width=True
            )

            # --------------------------------
            # 3. RATING VS DELIVERY PERFORMANCE
            # --------------------------------

            st.subheader("Rating vs Delivery Performance")

            fig_delivery = px.line(
                rating_delivery_df,
                x="review_score",
                y="average_delivery_days",
                markers=True,
                hover_data=[
                    "total_orders",
                    "average_delivery_delay_days",
                    "delayed_orders"
                ],
                labels={
                    "review_score": "Customer Review Score",
                    "average_delivery_days": "Average Delivery Days"
                },
                title="Average Delivery Time by Review Score",
                template="plotly_white"
            )

            fig_delivery.update_layout(
                title_x=0.5,
                xaxis=dict(dtick=1)
            )

            st.plotly_chart(
                fig_delivery,
                use_container_width=True
            )

            # --------------------------------
            # AVERAGE DELIVERY DELAY BY RATING
            # --------------------------------

            fig_delay = px.bar(
                rating_delivery_df,
                x="review_score",
                y="average_delivery_delay_days",
                color="average_delivery_delay_days",
                labels={
                    "review_score": "Review Score",
                    "average_delivery_delay_days": (
                        "Average Difference from Estimated Delivery Date (Days)"
                    )
                },
                title="Actual vs Estimated Delivery Date by Review Score",
                template="plotly_white"
            )

            fig_delay.update_layout(
                title_x=0.5,
                xaxis=dict(dtick=1)
            )

            st.plotly_chart(
                fig_delay,
                use_container_width=True
            )

            st.caption(
            "Negative values indicate early delivery; "
            "positive values indicate late delivery."
            )

            # --------------------------------
            # CUSTOMER EXPERIENCE DATA TABLES
            # --------------------------------

            with st.expander("View Review Score Distribution"):
                st.dataframe(
                    review_df,
                    use_container_width=True
                )

            with st.expander("View Reviews by Category"):
                st.dataframe(
                    category_review_df,
                    use_container_width=True
                )

            with st.expander("View Rating vs Delivery Data"):
                st.dataframe(
                    rating_delivery_df,
                    use_container_width=True
                )

        except Exception as error:

            st.error(f"Customer Experience Error: {error}")


elif selected_section == "7. Business Insights":

    st.title("Cart2Insights — 7. Business Insights")

    st.markdown(
        "Transforming e-commerce data into actionable "
        "business observations and recommendations."
    )

    if database_connected:

        try:
            # Retrieve existing SQL analysis results
            kpi_df = get_business_kpis()
            status_df = get_order_status_counts()
            category_df = get_category_revenue()
            state_df = get_state_sales_revenue()
            repeat_df = get_new_vs_repeat_customers()
            delivery_df = get_delivery_delay_vs_review()

            # --------------------------------
            # BUSINESS PERFORMANCE SUMMARY
            # --------------------------------

            st.subheader("Business Performance Summary")

            kpi = kpi_df.iloc[0]

            col1, col2, col3 = st.columns(3)

            col1.metric(
                "Total Revenue",
                f"R$ {float(kpi['total_revenue']):,.2f}"
            )

            col2.metric(
                "Total Orders",
                f"{int(kpi['total_orders']):,}"
            )

            col3.metric(
                "Average Review Score",
                f"{float(kpi['average_review_score']):.2f} / 5"
            )

            st.markdown("---")

            # --------------------------------
            # INSIGHT 1: BUSINESS PERFORMANCE
            # --------------------------------

            st.subheader("1. Overall Business Performance")

            total_orders = status_df["order_count"].sum()

            delivered_orders = status_df.loc[
                status_df["order_status"] == "delivered",
                "order_count"
            ].sum()

            delivery_percentage = (
                delivered_orders / total_orders * 100
                if total_orders else 0
            )

            st.markdown(
                f"""
                **Observation:** The business generated revenue of
                R$ {float(kpi['total_revenue']):,.2f} from
                {int(kpi['total_orders']):,} orders.
                Approximately {delivery_percentage:.2f}% of orders
                reached the delivered status.

                **Interpretation:** The dataset indicates a high
                proportion of successfully delivered orders.

                **Business Impact:** Maintaining delivery reliability
                and monitoring non-delivered orders can help protect
                customer satisfaction and business performance.
                """
            )

            st.markdown("---")

            # --------------------------------
            # INSIGHT 2: SALES PERFORMANCE
            # --------------------------------

            st.subheader("2. Sales and Product Performance")

            if not category_df.empty:

                top_category = category_df.iloc[0]

                st.markdown(
                    f"""
                    **Observation:** The leading product category
                    by revenue is **{top_category['product_category']}**,
                    generating R$ {float(top_category['total_revenue']):,.2f}.

                    **Interpretation:** This category contributes
                    strongly to the revenue generated by the business.

                    **Business Impact:** The company can monitor
                    inventory availability and category-level demand
                    to improve sales planning.
                    """
                )

            if not state_df.empty:

                top_state = state_df.iloc[0]

                st.markdown(
                    f"""
                    **Geographical Observation:** **{top_state['customer_state']}**
                    is the leading state by sales revenue among the
                    states analyzed, with R$
                    {float(top_state['total_revenue']):,.2f}.

                    **Business Impact:** Sales and delivery strategies
                    can prioritize high-revenue geographical markets.
                    """
                )

            st.markdown("---")

            # --------------------------------
            # INSIGHT 3: CUSTOMER LOYALTY
            # --------------------------------

            st.subheader("3. Customer Loyalty and Retention")

            total_customers = repeat_df["customer_count"].sum()

            repeat_customers = repeat_df.loc[
                repeat_df["customer_type"]
                == "Repeat Customer (2+ Orders)",
                "customer_count"
            ].sum()

            repeat_percentage = (
                repeat_customers / total_customers * 100
                if total_customers else 0
            )

            st.markdown(
                f"""
                **Observation:** {repeat_percentage:.2f}% of
                identified customers made two or more orders.

                **Interpretation:** The customer dataset contains
                a comparatively small repeat-purchase segment.

                **Business Impact:** Loyalty programmes, targeted
                offers and personalized communication could help
                encourage repeat purchases.
                """
            )

            st.markdown("---")

            # --------------------------------
            # INSIGHT 4: DELIVERY & SATISFACTION
            # --------------------------------

            st.subheader("4. Delivery and Customer Satisfaction")

            low_rating = delivery_df.loc[
                delivery_df["review_score"] == 1
            ]

            high_rating = delivery_df.loc[
                delivery_df["review_score"] == 5
            ]

            if not low_rating.empty and not high_rating.empty:

                low_days = float(
                    low_rating["average_delivery_days"].iloc[0]
                )

                high_days = float(
                    high_rating["average_delivery_days"].iloc[0]
                )

                st.markdown(
                    f"""
                    **Observation:** Orders with a 1-star rating
                    had an average delivery duration of
                    {low_days:.2f} days, compared with
                    {high_days:.2f} days for 5-star orders.

                    **Interpretation:** Lower ratings are associated
                    with longer average delivery durations in this
                    analysis.

                    **Business Impact:** Improving delivery speed
                    and communicating delays proactively may help
                    improve customer experience.
                    """
                )

            else:
                st.info(
                    "Insufficient data to compare 1-star and 5-star "
                    "delivery performance."
                )

            # T-test result from Step 9
            st.info(
                "Statistical evidence: The Independent Two-Sample "
                "T-Test found a significant difference in review "
                "scores between delayed and on-time/early orders "
                "(p < 0.001)."
            )

            st.markdown("---")

            # --------------------------------
            # INSIGHT 5: CATEGORY PERFORMANCE
            # --------------------------------

            st.subheader("5. Product Category Performance")

            st.markdown(
                """
                **Observation:** The One-Way ANOVA produced an
                F-statistic of 151.8765 with p < 0.001.

                **Interpretation:** There is statistical evidence
                that average category-level order values differ
                across product categories.

                **Business Impact:** Category-specific pricing,
                inventory planning and product strategies can be
                considered based on their performance.

                **Statistical limitation:** Levene's test indicated
                unequal variances. The ANOVA result should therefore
                be interpreted cautiously, and post-hoc analysis
                is needed to identify specific category differences.
                """
            )

            st.markdown("---")

            # --------------------------------
            # INSIGHT 6: PAYMENT METHOD
            # --------------------------------

            st.subheader("6. Payment Method and Order Status")

            st.markdown(
                """
                **Observation:** The Chi-Square test produced
                a statistic of 234.7617, with p < 0.001.

                **Interpretation:** Payment method and grouped
                order status have a statistically significant
                association. However, Cramer's V of 0.0344
                indicates a very weak relationship.

                **Business Impact:** Payment methods can be
                monitored as part of order analysis, but payment
                method alone should not be treated as a strong
                predictor of order completion.
                """
            )

            st.markdown("---")

            # --------------------------------
            # FINAL BUSINESS RECOMMENDATIONS
            # --------------------------------

            st.subheader("Overall Business Recommendations")

            recommendations = [
                "Improve delivery monitoring and proactively manage delayed orders.",
                "Strengthen customer retention through loyalty programmes.",
                "Use category-level revenue analysis for inventory and sales planning.",
                "Monitor performance across geographical markets.",
                "Continue tracking customer reviews to identify service improvement areas.",
                "Evaluate payment and order-status patterns without assuming causation."
            ]

            for recommendation in recommendations:
                st.markdown(f"- {recommendation}")

        except Exception as error:

            st.error(f"Business Insights Error: {error}")


