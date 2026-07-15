import pandas as pd
import sqlite3
import os

# ============================================================
# PATHS
# ============================================================
base_path = os.path.join(os.path.expanduser("~"), "Desktop",
                          "data-analytics-portfolio",
                          "01-financial-performance-analysis")

db_path      = os.path.join(base_path, "sql", "nexora.db")
sql_path     = os.path.join(base_path, "sql")
exports_path = os.path.join(base_path, "exports", "reports")

conn = sqlite3.connect(db_path)

print("=" * 65)
print("🗄️  NEXORA RETAIL GROUP - SQL ANALYSIS RESULTS")
print("=" * 65)

# ============================================================
# HELPER FUNCTION
# ============================================================
def run_query(title, query, save_name=None):
    print(f"\n{'─'*65}")
    print(f"📊 {title}")
    print(f"{'─'*65}")
    df = pd.read_sql_query(query, conn)
    print(df.to_string(index=False))

    if save_name:
        path = os.path.join(exports_path, f"{save_name}.csv")
        df.to_csv(path, index=False)
        print(f"\n   💾 Saved: {save_name}.csv")
    return df

# ============================================================
# KPI QUERIES
# ============================================================

run_query(
    "QUERY 1: OVERALL BUSINESS PERFORMANCE",
    """
    SELECT
        year,
        COUNT(transaction_id)                             AS total_orders,
        ROUND(SUM(net_revenue), 2)                        AS net_revenue,
        ROUND(SUM(gross_profit), 2)                       AS gross_profit,
        ROUND(SUM(gross_profit)/SUM(net_revenue)*100, 1)  AS gross_margin_pct,
        ROUND(AVG(discount_pct)*100, 1)                   AS avg_discount_pct,
        ROUND(SUM(discount_amount), 2)                    AS total_discounts
    FROM transactions
    WHERE order_status = 'Completed'
    GROUP BY year
    ORDER BY year;
    """,
    save_name="sql_01_business_performance"
)

run_query(
    "QUERY 2: YEAR-OVER-YEAR GROWTH",
    """
    WITH yearly AS (
        SELECT year,
               ROUND(SUM(net_revenue), 2)  AS net_revenue,
               ROUND(SUM(gross_profit), 2) AS gross_profit
        FROM transactions
        WHERE order_status = 'Completed'
        GROUP BY year
    )
    SELECT
        curr.year,
        curr.net_revenue,
        curr.gross_profit,
        ROUND((curr.net_revenue - prev.net_revenue)
              / prev.net_revenue * 100, 1)     AS revenue_growth_pct,
        ROUND((curr.gross_profit - prev.gross_profit)
              / prev.gross_profit * 100, 1)    AS profit_growth_pct,
        ROUND(
            ((curr.gross_profit - prev.gross_profit)
             / prev.gross_profit * 100)
            -
            ((curr.net_revenue - prev.net_revenue)
             / prev.net_revenue * 100)
        , 1)                                   AS growth_gap_pct
    FROM yearly curr
    LEFT JOIN yearly prev ON curr.year = prev.year + 1
    ORDER BY curr.year;
    """,
    save_name="sql_02_yoy_growth"
)

run_query(
    "QUERY 3: CATEGORY PROFITABILITY",
    """
    SELECT
        category,
        year,
        COUNT(transaction_id)                              AS orders,
        ROUND(SUM(net_revenue), 2)                         AS net_revenue,
        ROUND(SUM(gross_profit), 2)                        AS gross_profit,
        ROUND(SUM(gross_profit)/SUM(net_revenue)*100, 1)   AS margin_pct,
        ROUND(AVG(discount_pct)*100, 1)                    AS avg_discount_pct,
        RANK() OVER (
            PARTITION BY year
            ORDER BY SUM(gross_profit) DESC
        )                                                  AS profit_rank
    FROM transactions
    WHERE order_status = 'Completed'
    GROUP BY category, year
    ORDER BY year, profit_rank;
    """,
    save_name="sql_03_category_profitability"
)

run_query(
    "QUERY 4: TOP 10 MOST VALUABLE CUSTOMERS",
    """
    WITH customer_metrics AS (
        SELECT
            t.customer_id,
            c.customer_name,
            c.segment,
            c.region,
            COUNT(t.transaction_id)           AS frequency,
            ROUND(SUM(t.net_revenue), 2)      AS total_revenue,
            ROUND(SUM(t.gross_profit), 2)     AS total_profit,
            ROUND(AVG(t.discount_pct)*100, 1) AS avg_discount
        FROM transactions t
        JOIN customers c ON t.customer_id = c.customer_id
        WHERE t.order_status = 'Completed'
        GROUP BY t.customer_id, c.customer_name, c.segment, c.region
    )
    SELECT
        customer_id,
        customer_name,
        segment,
        region,
        frequency,
        total_revenue,
        total_profit,
        avg_discount,
        RANK() OVER (ORDER BY total_revenue DESC)  AS revenue_rank,
        RANK() OVER (ORDER BY total_profit DESC)   AS profit_rank,
        CASE
            WHEN PERCENT_RANK() OVER (ORDER BY total_revenue) >= 0.80
            THEN 'Platinum'
            WHEN PERCENT_RANK() OVER (ORDER BY total_revenue) >= 0.60
            THEN 'Gold'
            WHEN PERCENT_RANK() OVER (ORDER BY total_revenue) >= 0.40
            THEN 'Silver'
            ELSE 'Bronze'
        END                                        AS customer_tier
    FROM customer_metrics
    ORDER BY revenue_rank
    LIMIT 10;
    """,
    save_name="sql_04_top_customers"
)

run_query(
    "QUERY 5: FULL P&L SUMMARY",
    """
    WITH revenue_summary AS (
        SELECT year,
            ROUND(SUM(gross_revenue), 2)   AS gross_revenue,
            ROUND(SUM(discount_amount), 2) AS total_discounts,
            ROUND(SUM(net_revenue), 2)     AS net_revenue,
            ROUND(SUM(total_cost), 2)      AS cogs,
            ROUND(SUM(gross_profit), 2)    AS gross_profit,
            ROUND(SUM(shipping_cost), 2)   AS shipping_cost
        FROM transactions
        WHERE order_status = 'Completed'
        GROUP BY year
    ),
    expense_summary AS (
        SELECT year,
            ROUND(SUM(amount), 2) AS total_opex
        FROM expenses
        GROUP BY year
    )
    SELECT
        r.year,
        r.gross_revenue,
        r.total_discounts,
        r.net_revenue,
        r.cogs,
        r.gross_profit,
        ROUND(r.gross_profit/r.net_revenue*100, 1) AS gross_margin_pct,
        e.total_opex,
        ROUND(r.gross_profit - e.total_opex, 2)    AS operating_profit,
        ROUND((r.gross_profit - e.total_opex)
              / r.net_revenue * 100, 1)            AS operating_margin_pct
    FROM revenue_summary r
    JOIN expense_summary e ON r.year = e.year
    ORDER BY r.year;
    """,
    save_name="sql_05_full_pl"
)

run_query(
    "QUERY 6: SALES REP PERFORMANCE",
    """
    SELECT
        sales_rep,
        manager,
        region,
        COUNT(transaction_id)                              AS total_orders,
        ROUND(SUM(net_revenue), 2)                         AS total_revenue,
        ROUND(SUM(gross_profit), 2)                        AS total_profit,
        ROUND(SUM(gross_profit)/SUM(net_revenue)*100, 1)   AS margin_pct,
        ROUND(AVG(discount_pct)*100, 1)                    AS avg_discount,
        RANK() OVER (ORDER BY SUM(net_revenue) DESC)       AS revenue_rank,
        RANK() OVER (ORDER BY SUM(gross_profit) DESC)      AS profit_rank
    FROM transactions
    WHERE order_status = 'Completed'
    GROUP BY sales_rep, manager, region
    ORDER BY total_profit DESC;
    """,
    save_name="sql_06_sales_rep_performance"
)

run_query(
    "QUERY 7: DISCOUNT RECOVERY ANALYSIS",
    """
    SELECT
        year,
        ROUND(SUM(discount_amount), 2)                    AS total_discounts,
        ROUND(SUM(discount_amount)/SUM(gross_revenue)*100,1)
                                                          AS discount_rate_pct,
        SUM(CASE WHEN discount_pct >= 0.20
            THEN 1 ELSE 0 END)                            AS heavy_discount_orders,
        ROUND(SUM(CASE WHEN discount_pct > 0.15
            THEN gross_revenue * (discount_pct - 0.15)
            ELSE 0 END), 2)                               AS recoverable_revenue,
        ROUND(SUM(CASE WHEN discount_pct > 0.15
            THEN gross_revenue * (discount_pct - 0.15) * 0.35
            ELSE 0 END), 2)                               AS recoverable_profit
    FROM transactions
    WHERE order_status = 'Completed'
    GROUP BY year
    ORDER BY year;
    """,
    save_name="sql_07_discount_recovery"
)

conn.close()

print("\n" + "=" * 65)
print(" All SQL queries executed successfully!")
print(f" Results saved to:\n   {exports_path}")
print("=" * 65)
print("\n Next Step: Excel Financial Model → Power BI Dashboard")