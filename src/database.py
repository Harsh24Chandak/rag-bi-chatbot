# database.py
# Handles all database connections and schema info
# The chatbot needs to know the schema to write good SQL

from sqlalchemy import create_engine, text
import pandas as pd
import os

# Database path
DB_PATH = os.path.join(
    os.path.dirname(__file__), '..', 'data', 'ecommerce.db'
)

engine = create_engine(f'sqlite:///{DB_PATH}')

# ── Schema description ────────────────────────────────────────
# We write this manually so the LLM knows exactly
# what tables and columns exist
# This is called "schema grounding" — critical for good SQL

SCHEMA_DESCRIPTION = """
You have access to a SQLite database with these tables:

TABLE: orders
- order_id (text, primary key)
- customer_id (text)
- order_status (text): 'delivered', 'shipped', etc.
- order_purchase_timestamp (text): date and time of purchase
- order_delivered_customer_date (text): delivery date
- purchase_year (integer): extracted year
- purchase_month (integer): extracted month  
- purchase_date (text): date only YYYY-MM-DD
- delivery_days (integer): days taken to deliver

TABLE: customers
- customer_id (text, primary key)
- customer_city (text)
- customer_state (text): Brazilian state code e.g. SP, RJ

TABLE: order_items
- order_id (text)
- product_id (text)
- seller_id (text)
- price (real): item price
- freight_value (real): shipping cost

TABLE: products
- product_id (text, primary key)
- product_category_name (text): category in Portuguese

TABLE: payments
- order_id (text)
- payment_type (text): credit_card, boleto, etc.
- payment_value (real): amount paid

TABLE: sellers
- seller_id (text, primary key)
- seller_city (text)
- seller_state (text)

IMPORTANT RULES:
- Always JOIN payments ON order_id for revenue queries
- Filter WHERE order_status = 'delivered' for accurate stats
- Use strftime('%Y-%m', order_purchase_timestamp) for monthly grouping
- Revenue = SUM(payment_value) from payments table
- Always use LIMIT to avoid huge results (max 20 rows)
- Round monetary values to 2 decimal places
"""

# ── Sample queries for few-shot learning ─────────────────────
# These teach the LLM the correct SQL patterns
EXAMPLE_QUERIES = """
EXAMPLE QUERIES:

Q: What is the total revenue?
SQL: SELECT ROUND(SUM(p.payment_value), 2) AS total_revenue
     FROM payments p
     JOIN orders o ON p.order_id = o.order_id
     WHERE o.order_status = 'delivered'

Q: What are the top 5 product categories by revenue?
SQL: SELECT pr.product_category_name AS category,
            ROUND(SUM(p.payment_value), 2) AS revenue,
            COUNT(DISTINCT o.order_id) AS orders
     FROM orders o
     JOIN order_items oi ON o.order_id = oi.order_id
     JOIN products pr ON oi.product_id = pr.product_id
     JOIN payments p ON o.order_id = p.order_id
     WHERE o.order_status = 'delivered'
     GROUP BY category
     ORDER BY revenue DESC
     LIMIT 5

Q: Which states have the most orders?
SQL: SELECT c.customer_state AS state,
            COUNT(DISTINCT o.order_id) AS total_orders
     FROM orders o
     JOIN customers c ON o.customer_id = c.customer_id
     WHERE o.order_status = 'delivered'
     GROUP BY state
     ORDER BY total_orders DESC
     LIMIT 10

Q: What is the average delivery time?
SQL: SELECT ROUND(AVG(delivery_days), 1) AS avg_delivery_days,
            MIN(delivery_days) AS min_days,
            MAX(delivery_days) AS max_days
     FROM orders
     WHERE order_status = 'delivered'
     AND delivery_days IS NOT NULL
     AND delivery_days > 0
"""


def run_query(sql: str) -> pd.DataFrame:
    """
    Executes a SQL query and returns results as DataFrame.
    Includes error handling for bad queries.
    """
    try:
        with engine.connect() as conn:
            result = pd.read_sql(text(sql), conn)
        return result
    except Exception as e:
        return pd.DataFrame({'error': [str(e)]})


def get_table_info() -> str:
    """Returns schema + examples for the LLM prompt."""
    return SCHEMA_DESCRIPTION + "\n" + EXAMPLE_QUERIES