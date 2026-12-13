import pandas as pd
from database import get_connection


def run_query(query, params=None):
    """
    Execute an SQL query and return the result as a DataFrame.
    """

    connection = None
    cursor = None

    try:
        connection = get_connection()
        cursor = connection.cursor()

        cursor.execute(query, params or ())

        rows = cursor.fetchall()
        columns = [column[0] for column in cursor.description]

        return pd.DataFrame(rows, columns=columns)

    finally:
        if cursor:
            cursor.close()

        if connection and connection.is_connected():
            connection.close()


# ----------------------------------------
# 1. BUSINESS OVERVIEW
# ----------------------------------------

def get_business_kpis():

    query = """
    SELECT

        (SELECT SUM(price + freight_value)
         FROM order_items) AS total_revenue,

        (SELECT COUNT(DISTINCT order_id)
         FROM orders) AS total_orders,

        (SELECT COUNT(DISTINCT customer_unique_id)
         FROM customers) AS total_customers,

        (SELECT COUNT(DISTINCT seller_id)
         FROM sellers) AS total_sellers,

        (SELECT
            SUM(price + freight_value) /
            NULLIF((SELECT COUNT(DISTINCT order_id) FROM orders), 0)
         FROM order_items) AS average_order_value,

        (SELECT ROUND(AVG(review_score), 2)
         FROM reviews) AS average_review_score
    """

    return run_query(query)


def get_order_status_counts():

    query = """
    SELECT
        order_status,
        COUNT(DISTINCT order_id) AS order_count

    FROM orders

    GROUP BY order_status

    ORDER BY order_count DESC
    """

    return run_query(query)

# ----------------------------------------
# 2. SALES ANALYSIS
# ----------------------------------------

def get_monthly_revenue():

    query = """
    SELECT
        DATE_FORMAT(o.order_purchase_timestamp, '%Y-%m')
            AS sales_month,

        SUM(oi.price + oi.freight_value)
            AS monthly_revenue,

        COUNT(DISTINCT o.order_id)
            AS total_orders

    FROM orders o

    INNER JOIN order_items oi
        ON o.order_id = oi.order_id

    WHERE o.order_purchase_timestamp IS NOT NULL
      AND o.order_purchase_timestamp < '2018-09-01'

    GROUP BY DATE_FORMAT(
        o.order_purchase_timestamp, '%Y-%m'
    )

    HAVING SUM(oi.price + oi.freight_value) > 0

    ORDER BY sales_month
    """

    return run_query(query)

def get_category_revenue():

    query = """
    SELECT
        COALESCE(
            ct.product_category_name_english,
            p.product_category_name,
            'Uncategorized'
        ) AS product_category,

        SUM(oi.price + oi.freight_value) AS total_revenue,
        COUNT(*) AS order_item_count

    FROM order_items oi

    INNER JOIN products p
        ON oi.product_id = p.product_id

    LEFT JOIN category_translation ct
        ON p.product_category_name = ct.product_category_name

    GROUP BY product_category

    ORDER BY total_revenue DESC

    LIMIT 10
    """

    return run_query(query)


def get_top_selling_products():

    query = """
    SELECT
        oi.product_id,

        COALESCE(
            ct.product_category_name_english,
            p.product_category_name,
            'Uncategorized'
        ) AS product_category,

        COUNT(*) AS order_item_count,

        SUM(oi.price + oi.freight_value) AS total_revenue

    FROM order_items oi

    INNER JOIN products p
        ON oi.product_id = p.product_id

    LEFT JOIN category_translation ct
        ON p.product_category_name = ct.product_category_name

    GROUP BY oi.product_id, product_category

    ORDER BY order_item_count DESC

    LIMIT 10
    """

    return run_query(query)


def get_state_sales_revenue():

    query = """
    SELECT
        c.customer_state,

        SUM(oi.price + oi.freight_value) AS total_revenue,

        COUNT(DISTINCT o.order_id) AS total_orders,

        COUNT(DISTINCT c.customer_unique_id) AS unique_customers

    FROM orders o

    INNER JOIN customers c
        ON o.customer_id = c.customer_id

    INNER JOIN order_items oi
        ON o.order_id = oi.order_id

    GROUP BY c.customer_state

    ORDER BY total_revenue DESC

    LIMIT 10
    """

    return run_query(query)


# ----------------------------------------
# 3. CUSTOMER ANALYSIS
# ----------------------------------------

def get_customer_distribution():

    query = """
    SELECT
        c.customer_state,
        COUNT(DISTINCT c.customer_unique_id)
            AS unique_customers

    FROM customers c

    GROUP BY c.customer_state

    ORDER BY unique_customers DESC

    LIMIT 10
    """

    return run_query(query)


def get_customer_spending():

    query = """
    SELECT
        c.customer_unique_id,

        COUNT(DISTINCT o.order_id) AS total_orders,

        SUM(oi.price + oi.freight_value) AS total_spending,

        AVG(oi.price + oi.freight_value) AS average_item_value

    FROM customers c

    INNER JOIN orders o
        ON c.customer_id = o.customer_id

    INNER JOIN order_items oi
        ON o.order_id = oi.order_id

    GROUP BY c.customer_unique_id

    ORDER BY total_spending DESC
    """

    return run_query(query)


def get_new_vs_repeat_customers():

    query = """
    SELECT
        customer_type,
        COUNT(*) AS customer_count

    FROM (
        SELECT
            c.customer_unique_id,

            CASE
                WHEN COUNT(DISTINCT o.order_id) = 1
                    THEN 'New Customer (1 Order)'
                ELSE 'Repeat Customer (2+ Orders)'
            END AS customer_type

        FROM customers c

        INNER JOIN orders o
            ON c.customer_id = o.customer_id

        GROUP BY c.customer_unique_id

    ) AS customer_summary

    GROUP BY customer_type

    ORDER BY customer_count DESC
    """

    return run_query(query)


def get_top_customers():

    query = """
    SELECT
        c.customer_unique_id,

        COUNT(DISTINCT o.order_id) AS total_orders,

        SUM(oi.price + oi.freight_value) AS total_spending

    FROM customers c

    INNER JOIN orders o
        ON c.customer_id = o.customer_id

    INNER JOIN order_items oi
        ON o.order_id = oi.order_id

    GROUP BY c.customer_unique_id

    ORDER BY total_spending DESC

    LIMIT 10
    """

    return run_query(query)


# ----------------------------------------
# 4. SELLER & PRODUCT ANALYSIS
# ----------------------------------------

def get_top_sellers():

    query = """
    WITH seller_metrics AS (
        SELECT
            seller_id,
            COUNT(DISTINCT order_id) AS total_orders,
            COUNT(*) AS items_sold,
            SUM(price + freight_value) AS seller_revenue

        FROM order_items

        GROUP BY seller_id
    ),

    ranked_sellers AS (
        SELECT
            seller_id,
            total_orders,
            items_sold,
            seller_revenue,

            ROW_NUMBER() OVER (
                ORDER BY total_orders DESC
            ) AS seller_rank

        FROM seller_metrics
    )

    SELECT
        rs.seller_rank,
        rs.seller_id,
        s.seller_state,
        rs.total_orders,
        rs.items_sold,
        rs.seller_revenue

    FROM ranked_sellers rs

    INNER JOIN sellers s
        ON rs.seller_id = s.seller_id

    WHERE rs.seller_rank <= 10

    ORDER BY rs.seller_rank
    """

    return run_query(query)


def get_seller_revenue():

    query = """
    SELECT
        s.seller_id,
        s.seller_state,

        COUNT(DISTINCT oi.order_id) AS total_orders,

        COUNT(*) AS items_sold,

        SUM(oi.price + oi.freight_value) AS total_revenue

    FROM sellers s

    INNER JOIN order_items oi
        ON s.seller_id = oi.seller_id

    GROUP BY
        s.seller_id,
        s.seller_state

    ORDER BY total_revenue DESC

    LIMIT 10
    """

    return run_query(query)


def get_category_performance():

    query = """
    SELECT
        COALESCE(
            ct.product_category_name_english,
            p.product_category_name,
            'Uncategorized'
        ) AS product_category,

        COUNT(DISTINCT oi.product_id) AS total_products,

        COUNT(*) AS items_sold,

        COUNT(DISTINCT oi.order_id) AS total_orders,

        SUM(oi.price + oi.freight_value) AS total_revenue,

        AVG(oi.price) AS average_item_price

    FROM order_items oi

    INNER JOIN products p
        ON oi.product_id = p.product_id

    LEFT JOIN category_translation ct
        ON p.product_category_name = ct.product_category_name

    GROUP BY product_category

    ORDER BY total_revenue DESC

    LIMIT 10
    """

    return run_query(query)


def get_product_performance():

    query = """
    SELECT
        oi.product_id,

        COALESCE(
            ct.product_category_name_english,
            p.product_category_name,
            'Uncategorized'
        ) AS product_category,

        COUNT(*) AS items_sold,

        COUNT(DISTINCT oi.order_id) AS total_orders,

        SUM(oi.price + oi.freight_value) AS total_revenue,

        AVG(oi.price) AS average_price

    FROM order_items oi

    INNER JOIN products p
        ON oi.product_id = p.product_id

    LEFT JOIN category_translation ct
        ON p.product_category_name = ct.product_category_name

    GROUP BY
        oi.product_id,
        product_category

    ORDER BY items_sold DESC

    LIMIT 10
    """

    return run_query(query)


def get_seller_ratings():

    query = """
    WITH order_seller AS (

        SELECT DISTINCT
            order_id,
            seller_id

        FROM order_items

    ),

    order_reviews AS (

        SELECT
            order_id,
            AVG(review_score) AS average_review_score

        FROM reviews

        GROUP BY order_id

    )

    SELECT
        s.seller_id,
        s.seller_state,

        COUNT(os.order_id) AS reviewed_orders,

        ROUND(
            AVG(r.average_review_score), 2
        ) AS average_rating

    FROM sellers s

    INNER JOIN order_seller os
        ON s.seller_id = os.seller_id

    INNER JOIN order_reviews r
        ON os.order_id = r.order_id

    GROUP BY
        s.seller_id,
        s.seller_state

    HAVING COUNT(os.order_id) >= 20

    ORDER BY average_rating DESC, reviewed_orders DESC

    LIMIT 10
    """

    return run_query(query)


# ----------------------------------------
# 5. DELIVERY ANALYSIS
# ----------------------------------------

def get_average_delivery_time():

    query = """
    SELECT
        ROUND(
            AVG(
                DATEDIFF(
                    order_delivered_customer_date,
                    order_purchase_timestamp
                )
            ), 2
        ) AS average_delivery_days,

        COUNT(*) AS delivered_orders

    FROM orders

    WHERE order_status = 'delivered'
      AND order_purchase_timestamp IS NOT NULL
      AND order_delivered_customer_date IS NOT NULL
    """

    return run_query(query)


def get_delivery_status_counts():

    query = """
    SELECT
        CASE
            WHEN DATE(order_delivered_customer_date)
                 <= DATE(order_estimated_delivery_date)
                THEN 'On Time / Early'
            ELSE 'Delayed'
        END AS delivery_status,

        COUNT(*) AS order_count

    FROM orders

    WHERE order_status = 'delivered'
      AND order_delivered_customer_date IS NOT NULL
      AND order_estimated_delivery_date IS NOT NULL

    GROUP BY delivery_status

    ORDER BY order_count DESC
    """

    return run_query(query)


def get_delivery_by_location():

    query = """
    SELECT
        c.customer_state,

        COUNT(o.order_id) AS total_delivered_orders,

        ROUND(
            AVG(
                DATEDIFF(
                    o.order_delivered_customer_date,
                    o.order_purchase_timestamp
                )
            ), 2
        ) AS average_delivery_days,

        SUM(
            CASE
                WHEN DATE(o.order_delivered_customer_date)
                     <= DATE(o.order_estimated_delivery_date)
                    THEN 1
                ELSE 0
            END
        ) AS on_time_orders,

        SUM(
            CASE
                WHEN DATE(o.order_delivered_customer_date)
                     > DATE(o.order_estimated_delivery_date)
                    THEN 1
                ELSE 0
            END
        ) AS delayed_orders,

        ROUND(
            100.0 * SUM(
                CASE
                    WHEN DATE(o.order_delivered_customer_date)
                         <= DATE(o.order_estimated_delivery_date)
                        THEN 1
                    ELSE 0
                END
            ) / COUNT(o.order_id), 2
        ) AS on_time_percentage

    FROM orders o

    INNER JOIN customers c
        ON o.customer_id = c.customer_id

    WHERE o.order_status = 'delivered'
      AND o.order_purchase_timestamp IS NOT NULL
      AND o.order_delivered_customer_date IS NOT NULL
      AND o.order_estimated_delivery_date IS NOT NULL

    GROUP BY c.customer_state

    ORDER BY average_delivery_days DESC
    """

    return run_query(query)


def get_delivery_delay_vs_review():

    query = """
    WITH order_reviews AS (

        SELECT
            order_id,
            AVG(review_score) AS average_review_score

        FROM reviews

        GROUP BY order_id

    ),

    delivery_metrics AS (

        SELECT
            o.order_id,

            DATEDIFF(
                o.order_delivered_customer_date,
                o.order_estimated_delivery_date
            ) AS delivery_delay_days,

            DATEDIFF(
                o.order_delivered_customer_date,
                o.order_purchase_timestamp
            ) AS delivery_days,

            r.average_review_score

        FROM orders o

        INNER JOIN order_reviews r
            ON o.order_id = r.order_id

        WHERE o.order_status = 'delivered'
          AND o.order_delivered_customer_date IS NOT NULL
          AND o.order_estimated_delivery_date IS NOT NULL
          AND o.order_purchase_timestamp IS NOT NULL

    )

    SELECT
        ROUND(average_review_score, 0) AS review_score,

        COUNT(*) AS total_orders,

        ROUND(AVG(delivery_days), 2) AS average_delivery_days,

        ROUND(
            AVG(delivery_delay_days), 2
        ) AS average_delivery_delay_days,

        SUM(
            CASE
                WHEN delivery_delay_days > 0 THEN 1
                ELSE 0
            END
        ) AS delayed_orders

    FROM delivery_metrics

    GROUP BY ROUND(average_review_score, 0)

    ORDER BY review_score
    """

    return run_query(query)

# ----------------------------------------
# 6. CUSTOMER EXPERIENCE
# ----------------------------------------

def get_review_score_distribution():

    query = """
    SELECT
        review_score,

        COUNT(*) AS review_count,

        ROUND(
            100.0 * COUNT(*) /
            (SELECT COUNT(*)
             FROM reviews
             WHERE review_score IS NOT NULL),
            2
        ) AS review_percentage

    FROM reviews

    WHERE review_score IS NOT NULL

    GROUP BY review_score

    ORDER BY review_score
    """

    return run_query(query)


def get_reviews_by_category():

    query = """
    WITH order_reviews AS (

        SELECT
            order_id,
            AVG(review_score) AS average_review_score

        FROM reviews

        WHERE review_score IS NOT NULL

        GROUP BY order_id

    ),

    order_categories AS (

        SELECT DISTINCT
            oi.order_id,

            COALESCE(
                ct.product_category_name_english,
                p.product_category_name,
                'Uncategorized'
            ) AS product_category

        FROM order_items oi

        INNER JOIN products p
            ON oi.product_id = p.product_id

        LEFT JOIN category_translation ct
            ON p.product_category_name =
               ct.product_category_name

    )

    SELECT
        oc.product_category,

        COUNT(DISTINCT oc.order_id) AS reviewed_orders,

        ROUND(
            AVG(r.average_review_score), 2
        ) AS average_review_score

    FROM order_categories oc

    INNER JOIN order_reviews r
        ON oc.order_id = r.order_id

    GROUP BY oc.product_category

    ORDER BY average_review_score DESC
    """

    return run_query(query)


def get_rating_vs_delivery_performance():

    query = """
    WITH order_reviews AS (

        SELECT
            order_id,
            AVG(review_score) AS average_review_score

        FROM reviews

        WHERE review_score IS NOT NULL

        GROUP BY order_id

    )

    SELECT
        ROUND(r.average_review_score, 0) AS review_score,

        COUNT(*) AS total_orders,

        ROUND(
            AVG(
                DATEDIFF(
                    o.order_delivered_customer_date,
                    o.order_purchase_timestamp
                )
            ), 2
        ) AS average_delivery_days,

        ROUND(
            AVG(
                DATEDIFF(
                    o.order_delivered_customer_date,
                    o.order_estimated_delivery_date
                )
            ), 2
        ) AS average_delivery_delay_days,

        SUM(
            CASE
                WHEN DATE(o.order_delivered_customer_date)
                     > DATE(o.order_estimated_delivery_date)
                THEN 1
                ELSE 0
            END
        ) AS delayed_orders

    FROM orders o

    INNER JOIN order_reviews r
        ON o.order_id = r.order_id

    WHERE o.order_status = 'delivered'

      AND o.order_purchase_timestamp IS NOT NULL

      AND o.order_delivered_customer_date IS NOT NULL

      AND o.order_estimated_delivery_date IS NOT NULL

    GROUP BY ROUND(r.average_review_score, 0)

    ORDER BY review_score
    """

    return run_query(query)
