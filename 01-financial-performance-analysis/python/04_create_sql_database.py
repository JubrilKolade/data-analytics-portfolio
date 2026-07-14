import pandas as pd
import sqlite3
import os

# ============================================================
# PATHS
# ============================================================
base_path = os.path.join(os.path.expanduser("~"), "Desktop",
                          "data-analytics-portfolio",
                          "01-financial-performance-analysis")

cleaned_path = os.path.join(base_path, "data", "cleaned")
sql_path     = os.path.join(base_path, "sql")
db_path      = os.path.join(sql_path, "nexora.db")

print("=" * 60)
print("  NEXORA RETAIL GROUP - BUILDING SQL DATABASE")
print("=" * 60)

# ============================================================
# LOAD CLEANED DATA
# ============================================================
print("\n Loading cleaned datasets...")

customers    = pd.read_csv(os.path.join(cleaned_path, "customers_clean.csv"))
products     = pd.read_csv(os.path.join(cleaned_path, "products_clean.csv"))
transactions = pd.read_csv(os.path.join(cleaned_path, "transactions_clean.csv"))
returns      = pd.read_csv(os.path.join(cleaned_path, "transactions_returned.csv"))
cancelled    = pd.read_csv(os.path.join(cleaned_path, "transactions_cancelled.csv"))
budget       = pd.read_csv(os.path.join(cleaned_path, "budget_clean.csv"))
expenses     = pd.read_csv(os.path.join(cleaned_path, "expenses_clean.csv"))

# Combine all transactions into one table with status intact
all_transactions = pd.concat(
    [transactions, returns, cancelled],
    ignore_index=True
)

print(f"    customers       : {len(customers):,} rows")
print(f"    products        : {len(products):,} rows")
print(f"    all_transactions: {len(all_transactions):,} rows")
print(f"    budget          : {len(budget):,} rows")
print(f"    expenses        : {len(expenses):,} rows")

# ============================================================
# CREATE SQLite DATABASE
# ============================================================
print(f"\n Creating database at:\n   {db_path}\n")

conn   = sqlite3.connect(db_path)
cursor = conn.cursor()

# ============================================================
# CREATE TABLES WITH PROPER SCHEMA
# ============================================================

cursor.executescript("""

    -- Drop tables if they exist (clean rebuild)
    DROP TABLE IF EXISTS transactions;
    DROP TABLE IF EXISTS customers;
    DROP TABLE IF EXISTS products;
    DROP TABLE IF EXISTS budget;
    DROP TABLE IF EXISTS expenses;

    -- CUSTOMERS TABLE
    CREATE TABLE customers (
        customer_id    TEXT PRIMARY KEY,
        customer_name  TEXT NOT NULL,
        segment        TEXT NOT NULL,
        city           TEXT NOT NULL,
        region         TEXT NOT NULL,
        credit_limit   REAL,
        join_date      TEXT
    );

    -- PRODUCTS TABLE
    CREATE TABLE products (
        product_id    TEXT PRIMARY KEY,
        product_name  TEXT NOT NULL,
        category      TEXT NOT NULL,
        unit_cost     REAL NOT NULL,
        unit_price    REAL NOT NULL,
        margin_pct    REAL
    );

    -- TRANSACTIONS TABLE (all orders including returns/cancelled)
    CREATE TABLE transactions (
        transaction_id    TEXT PRIMARY KEY,
        date              TEXT NOT NULL,
        year              INTEGER NOT NULL,
        month             INTEGER NOT NULL,
        quarter           TEXT NOT NULL,
        customer_id       TEXT NOT NULL,
        segment           TEXT NOT NULL,
        region            TEXT NOT NULL,
        city              TEXT NOT NULL,
        sales_rep         TEXT,
        manager           TEXT,
        product_id        TEXT NOT NULL,
        product_name      TEXT NOT NULL,
        category          TEXT NOT NULL,
        quantity          INTEGER NOT NULL,
        unit_price        REAL NOT NULL,
        unit_cost         REAL NOT NULL,
        discount_pct      REAL DEFAULT 0,
        gross_revenue     REAL,
        discount_amount   REAL,
        net_revenue       REAL,
        total_cost        REAL,
        shipping_cost     REAL,
        gross_profit      REAL,
        gross_margin_pct  REAL,
        order_status      TEXT NOT NULL,
        payment_method    TEXT,
        FOREIGN KEY (customer_id) REFERENCES customers(customer_id),
        FOREIGN KEY (product_id)  REFERENCES products(product_id)
    );

    -- BUDGET TABLE
    CREATE TABLE budget (
        year            INTEGER NOT NULL,
        quarter         TEXT NOT NULL,
        region          TEXT NOT NULL,
        category        TEXT NOT NULL,
        budget_revenue  REAL,
        budget_profit   REAL,
        budget_margin   REAL
    );

    -- EXPENSES TABLE
    CREATE TABLE expenses (
        year              INTEGER NOT NULL,
        month             INTEGER NOT NULL,
        quarter           TEXT NOT NULL,
        region            TEXT NOT NULL,
        expense_category  TEXT NOT NULL,
        amount            REAL NOT NULL
    );

""")

print("    Tables created with proper schema")

# ============================================================
# LOAD DATA INTO TABLES
# ============================================================
print("\n Loading data into tables...")

# Select only columns that match our schema
customers[["customer_id", "customer_name", "segment",
           "city", "region", "credit_limit", "join_date"]]\
    .to_sql("customers", conn, if_exists="append", index=False)
print(f"    customers    → {len(customers):,} rows inserted")

products[["product_id", "product_name", "category",
          "unit_cost", "unit_price", "margin_pct"]]\
    .to_sql("products", conn, if_exists="append", index=False)
print(f"     products     → {len(products):,} rows inserted")

all_transactions[[
    "transaction_id", "date", "year", "month", "quarter",
    "customer_id", "segment", "region", "city", "sales_rep",
    "manager", "product_id", "product_name", "category",
    "quantity", "unit_price", "unit_cost", "discount_pct",
    "gross_revenue", "discount_amount", "net_revenue",
    "total_cost", "shipping_cost", "gross_profit",
    "gross_margin_pct", "order_status", "payment_method"
]].to_sql("transactions", conn, if_exists="append", index=False)
print(f"    transactions → {len(all_transactions):,} rows inserted")

budget[["year", "quarter", "region", "category",
        "budget_revenue", "budget_profit", "budget_margin"]]\
    .to_sql("budget", conn, if_exists="append", index=False)
print(f"    budget       → {len(budget):,} rows inserted")

expenses[["year", "month", "quarter", "region",
          "expense_category", "amount"]]\
    .to_sql("expenses", conn, if_exists="append", index=False)
print(f"    expenses     → {len(expenses):,} rows inserted")

# ============================================================
# VERIFY DATABASE
# ============================================================
print("\n🔍 Verifying database contents...")

tables = ["customers", "products", "transactions", "budget", "expenses"]

for table in tables:
    count = cursor.execute(f"SELECT COUNT(*) FROM {table}").fetchone()[0]
    cols  = cursor.execute(
        f"PRAGMA table_info({table})"
    ).fetchall()
    print(f"    {table:<15} → {count:>6,} rows | {len(cols)} columns")

# ============================================================
# RUN A QUICK TEST QUERY
# ============================================================
print("\n Running test query...")

test_query = """
    SELECT
        year,
        COUNT(*)                            AS total_orders,
        ROUND(SUM(net_revenue), 2)          AS total_revenue,
        ROUND(SUM(gross_profit), 2)         AS total_profit,
        ROUND(AVG(gross_margin_pct), 1)     AS avg_margin_pct,
        ROUND(AVG(discount_pct) * 100, 1)   AS avg_discount_pct
    FROM transactions
    WHERE order_status = 'Completed'
    GROUP BY year
    ORDER BY year;
"""

result = pd.read_sql_query(test_query, conn)
print("\n   Year-over-Year Verification:")
print(result.to_string(index=False))

conn.commit()
conn.close()

print("\n" + "=" * 60)
print(" Database built successfully!")
print(f"\n Database location:")
print(f"   {db_path}")
print("\n   Next: Open SQL files and run business queries")
print("=" * 60)