-- ============================================================
-- NEXORA RETAIL GROUP - ADVANCED SQL QUERIES
-- Author: Jubril
-- Description: CTEs, Window Functions, Complex Business Logic
-- ============================================================


-- ============================================================
-- QUERY 1: BUDGET VS ACTUAL VARIANCE ANALYSIS
-- Business Question: Where are we missing targets the most?
-- ============================================================

WITH actuals AS (
    -- Aggregate actual performance
    SELECT
        year,
        quarter,
        region,
        category,
        ROUND(SUM(net_revenue), 2)  AS actual_revenue,
        ROUND(SUM(gross_profit), 2) AS actual_profit
    FROM transactions
    WHERE order_status = 'Completed'
    GROUP BY year, quarter, region, category
)
SELECT
    b.year,
    b.quarter,
    b.region,
    b.category,

    -- Budget targets
    ROUND(b.budget_revenue, 2)      AS budget_revenue,
    ROUND(b.budget_profit, 2)       AS budget_profit,

    -- Actuals
    COALESCE(a.actual_revenue, 0)   AS actual_revenue,
    COALESCE(a.actual_profit, 0)    AS actual_profit,

    -- Variance (positive = beat target, negative = missed)
    ROUND(
        COALESCE(a.actual_revenue, 0) - b.budget_revenue
    , 2)                            AS revenue_variance,

    ROUND(
        COALESCE(a.actual_profit, 0) - b.budget_profit
    , 2)                            AS profit_variance,

    -- Variance as percentage
    ROUND(
        (COALESCE(a.actual_revenue, 0) - b.budget_revenue)
        / b.budget_revenue * 100
    , 1)                            AS revenue_variance_pct,

    -- Performance flag
    CASE
        WHEN (COALESCE(a.actual_revenue, 0) - b.budget_revenue)
             / b.budget_revenue * 100 >= 5  THEN '🟢 Beat Target'
        WHEN (COALESCE(a.actual_revenue, 0) - b.budget_revenue)
             / b.budget_revenue * 100 >= -5 THEN '🟡 On Track'
        ELSE                                     '🔴 Missed Target'
    END                             AS performance_flag

FROM budget b
LEFT JOIN actuals a
    ON  b.year     = a.year
    AND b.quarter  = a.quarter
    AND b.region   = a.region
    AND b.category = a.category
ORDER BY b.year, b.quarter, revenue_variance_pct ASC;


-- ============================================================
-- QUERY 2: CUSTOMER RANKING & SEGMENTATION (RFM STYLE)
-- Business Question: Who are our most valuable customers?
-- ============================================================

WITH customer_metrics AS (
    SELECT
        t.customer_id,
        c.customer_name,
        c.segment,
        c.region,
        COUNT(t.transaction_id)          AS frequency,
        ROUND(SUM(t.net_revenue), 2)     AS total_revenue,
        ROUND(SUM(t.gross_profit), 2)    AS total_profit,
        ROUND(AVG(t.discount_pct)*100,1) AS avg_discount,
        MAX(t.date)                      AS last_purchase_date
    FROM transactions t
    JOIN customers c
        ON t.customer_id = c.customer_id
    WHERE t.order_status = 'Completed'
    GROUP BY t.customer_id, c.customer_name, c.segment, c.region
),
customer_ranked AS (
    SELECT
        *,
        -- Revenue rank (1 = highest revenue customer)
        RANK() OVER (ORDER BY total_revenue DESC)  AS revenue_rank,

        -- Profit rank
        RANK() OVER (ORDER BY total_profit DESC)   AS profit_rank,

        -- Frequency rank (1 = most orders)
        RANK() OVER (ORDER BY frequency DESC)      AS frequency_rank,

        -- Revenue percentile
        ROUND(
            PERCENT_RANK() OVER (
                ORDER BY total_revenue
            ) * 100
        , 1)                                       AS revenue_percentile
    FROM customer_metrics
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
    revenue_rank,
    profit_rank,
    revenue_percentile,

    -- Customer tier based on revenue percentile
    CASE
        WHEN revenue_percentile >= 80 THEN 'Platinum'
        WHEN revenue_percentile >= 60 THEN 'Gold'
        WHEN revenue_percentile >= 40 THEN 'Silver'
        ELSE                               'Bronze'
    END                                            AS customer_tier,

    -- Flag customers who buy a lot but generate low profit
    CASE
        WHEN revenue_rank <= 50 AND profit_rank > 100
        THEN '⚠️  High Revenue Low Profit'
        WHEN revenue_rank <= 50 AND profit_rank <= 50
        THEN '⭐ High Value'
        ELSE '📊 Standard'
    END                                            AS customer_flag

FROM customer_ranked
ORDER BY revenue_rank;


-- ============================================================
-- QUERY 3: MOVING AVERAGE & TREND ANALYSIS
-- Business Question: What is the underlying revenue trend?
-- ============================================================

WITH monthly_revenue AS (
    SELECT
        year,
        month,
        quarter,
        ROUND(SUM(net_revenue), 2)  AS monthly_revenue,
        ROUND(SUM(gross_profit), 2) AS monthly_profit
    FROM transactions
    WHERE order_status = 'Completed'
    GROUP BY year, month, quarter
)
SELECT
    year,
    month,
    quarter,
    monthly_revenue,
    monthly_profit,

    -- 3-month moving average (smooths out noise)
    ROUND(AVG(monthly_revenue) OVER (
        ORDER BY year, month
        ROWS BETWEEN 2 PRECEDING AND CURRENT ROW
    ), 2)                           AS revenue_3mo_avg,

    -- Previous month revenue
    LAG(monthly_revenue, 1) OVER (
        ORDER BY year, month
    )                               AS prev_month_revenue,

    -- Month-over-month change
    ROUND(
        monthly_revenue -
        LAG(monthly_revenue, 1) OVER (ORDER BY year, month)
    , 2)                            AS mom_change,

    -- Month-over-month % change
    ROUND(
        (monthly_revenue -
         LAG(monthly_revenue, 1) OVER (ORDER BY year, month))
        / LAG(monthly_revenue, 1) OVER (ORDER BY year, month)
        * 100
    , 1)                            AS mom_change_pct,

    -- Same month last year (YoY comparison)
    LAG(monthly_revenue, 12) OVER (
        ORDER BY year, month
    )                               AS same_month_last_year,

    -- Year-over-year % change
    ROUND(
        (monthly_revenue -
         LAG(monthly_revenue, 12) OVER (ORDER BY year, month))
        / LAG(monthly_revenue, 12) OVER (ORDER BY year, month)
        * 100
    , 1)                            AS yoy_change_pct

FROM monthly_revenue
ORDER BY year, month;


-- ============================================================
-- QUERY 4: OPERATING EXPENSE ANALYSIS
-- Business Question: Where are costs growing fastest?
-- ============================================================

WITH expense_yearly AS (
    SELECT
        expense_category,
        year,
        ROUND(SUM(amount), 2) AS annual_expense
    FROM expenses
    GROUP BY expense_category, year
),
expense_with_growth AS (
    SELECT
        curr.expense_category,
        curr.year,
        curr.annual_expense,
        prev.annual_expense         AS prev_year_expense,

        -- YoY growth amount
        ROUND(
            curr.annual_expense - prev.annual_expense
        , 2)                        AS yoy_growth_amount,

        -- YoY growth %
        ROUND(
            (curr.annual_expense - prev.annual_expense)
            / prev.annual_expense * 100
        , 1)                        AS yoy_growth_pct

    FROM expense_yearly curr
    LEFT JOIN expense_yearly prev
        ON  curr.expense_category = prev.expense_category
        AND curr.year             = prev.year + 1
)
SELECT
    expense_category,
    year,
    annual_expense,
    prev_year_expense,
    yoy_growth_amount,
    yoy_growth_pct,

    -- Expense share of total expenses that year
    ROUND(
        annual_expense / SUM(annual_expense) OVER (
            PARTITION BY year
        ) * 100
    , 1)                            AS expense_share_pct,

    -- Rank expenses by size within each year
    RANK() OVER (
        PARTITION BY year
        ORDER BY annual_expense DESC
    )                               AS expense_rank,

    -- Flag fast-growing expenses
    CASE
        WHEN yoy_growth_pct >= 30 THEN '🔴 Fast Growing'
        WHEN yoy_growth_pct >= 15 THEN '🟡 Moderate Growth'
        WHEN yoy_growth_pct >= 0  THEN '🟢 Stable'
        ELSE                          '🔵 Declining'
    END                             AS growth_flag

FROM expense_with_growth
WHERE year > 2022
ORDER BY year, expense_rank;


-- ============================================================
-- QUERY 5: FULL P&L SUMMARY (THE EXECUTIVE QUERY)
-- Business Question: Give me the complete P&L in one query
-- ============================================================

WITH revenue_summary AS (
    SELECT
        year,
        ROUND(SUM(gross_revenue), 2)    AS gross_revenue,
        ROUND(SUM(discount_amount), 2)  AS total_discounts,
        ROUND(SUM(net_revenue), 2)      AS net_revenue,
        ROUND(SUM(total_cost), 2)       AS cogs,
        ROUND(SUM(gross_profit), 2)     AS gross_profit,
        ROUND(SUM(shipping_cost), 2)    AS shipping_cost
    FROM transactions
    WHERE order_status = 'Completed'
    GROUP BY year
),
expense_summary AS (
    SELECT
        year,
        ROUND(SUM(amount), 2)           AS total_opex,
        ROUND(SUM(CASE WHEN expense_category = 'Salaries'
              THEN amount ELSE 0 END), 2) AS salaries,
        ROUND(SUM(CASE WHEN expense_category = 'Marketing'
              THEN amount ELSE 0 END), 2) AS marketing,
        ROUND(SUM(CASE WHEN expense_category = 'Logistics'
              THEN amount ELSE 0 END), 2) AS logistics,
        ROUND(SUM(CASE WHEN expense_category = 'Technology'
              THEN amount ELSE 0 END), 2) AS technology,
        ROUND(SUM(CASE WHEN expense_category = 'Rent & Utilities'
              THEN amount ELSE 0 END), 2) AS rent_utilities,
        ROUND(SUM(CASE WHEN expense_category = 'Administrative'
              THEN amount ELSE 0 END), 2) AS administrative
    FROM expenses
    GROUP BY year
)
SELECT
    r.year,

    -- Revenue Section
    r.gross_revenue,
    r.total_discounts,
    r.net_revenue,

    -- Cost Section
    r.cogs,
    r.gross_profit,
    ROUND(r.gross_profit / r.net_revenue * 100, 1) AS gross_margin_pct,

    -- Operating Expenses
    r.shipping_cost,
    e.salaries,
    e.marketing,
    e.logistics,
    e.technology,
    e.rent_utilities,
    e.administrative,
    e.total_opex,

    -- Operating Profit
    ROUND(r.gross_profit - e.total_opex, 2)        AS operating_profit,
    ROUND(
        (r.gross_profit - e.total_opex)
        / r.net_revenue * 100
    , 1)                                           AS operating_margin_pct,

    -- YoY Revenue Growth
    ROUND(
        (r.net_revenue -
         LAG(r.net_revenue) OVER (ORDER BY r.year))
        / LAG(r.net_revenue) OVER (ORDER BY r.year)
        * 100
    , 1)                                           AS revenue_growth_pct

FROM revenue_summary r
JOIN expense_summary e
    ON r.year = e.year
ORDER BY r.year;