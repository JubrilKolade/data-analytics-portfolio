-- ============================================================
-- NEXORA RETAIL GROUP - CORE KPI QUERIES
-- Author: Jubril
-- Database: nexora.db
-- Description: Fundamental business KPIs every analyst must know
-- ============================================================


-- ============================================================
-- QUERY 1: OVERALL BUSINESS PERFORMANCE SUMMARY
-- Business Question: How did the company perform each year?
-- ============================================================

SELECT
    year,
    COUNT(transaction_id)                           AS total_orders,
    SUM(quantity)                                   AS total_units_sold,
    ROUND(SUM(gross_revenue), 2)                    AS total_gross_revenue,
    ROUND(SUM(discount_amount), 2)                  AS total_discounts_given,
    ROUND(SUM(net_revenue), 2)                      AS total_net_revenue,
    ROUND(SUM(total_cost), 2)                       AS total_cogs,
    ROUND(SUM(gross_profit), 2)                     AS total_gross_profit,
    ROUND(SUM(shipping_cost), 2)                    AS total_shipping_cost,
    ROUND(SUM(gross_profit) - SUM(shipping_cost), 2)AS total_net_profit,
    ROUND(AVG(gross_margin_pct), 1)                 AS avg_gross_margin_pct,
    ROUND(AVG(discount_pct) * 100, 1)               AS avg_discount_pct
FROM transactions
WHERE order_status = 'Completed'
GROUP BY year
ORDER BY year;


-- ============================================================
-- QUERY 2: YEAR-OVER-YEAR GROWTH RATES
-- Business Question: How fast are we growing vs last year?
-- ============================================================

WITH yearly_totals AS (
    SELECT
        year,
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
    prev.net_revenue                                        AS prev_year_revenue,
    prev.gross_profit                                       AS prev_year_profit,

    -- Revenue Growth
    ROUND(
        (curr.net_revenue - prev.net_revenue)
        / prev.net_revenue * 100, 1
    )                                                       AS revenue_growth_pct,

    -- Profit Growth
    ROUND(
        (curr.gross_profit - prev.gross_profit)
        / prev.gross_profit * 100, 1
    )                                                       AS profit_growth_pct,

    -- Growth Gap (if negative: profit growing slower than revenue)
    ROUND(
        ((curr.gross_profit - prev.gross_profit) / prev.gross_profit * 100)
        -
        ((curr.net_revenue - prev.net_revenue) / prev.net_revenue * 100)
    , 1)                                                    AS growth_gap_pct

FROM yearly_totals curr
LEFT JOIN yearly_totals prev
    ON curr.year = prev.year + 1
ORDER BY curr.year;


-- ============================================================
-- QUERY 3: MONTHLY REVENUE TREND
-- Business Question: Are there seasonal patterns?
-- ============================================================

SELECT
    year,
    month,
    quarter,
    COUNT(transaction_id)          AS orders,
    ROUND(SUM(net_revenue), 2)     AS monthly_revenue,
    ROUND(SUM(gross_profit), 2)    AS monthly_profit,
    ROUND(AVG(gross_margin_pct),1) AS avg_margin_pct,

    -- Running total revenue within each year
    ROUND(SUM(SUM(net_revenue)) OVER (
        PARTITION BY year
        ORDER BY month
        ROWS BETWEEN UNBOUNDED PRECEDING AND CURRENT ROW
    ), 2)                           AS ytd_revenue

FROM transactions
WHERE order_status = 'Completed'
GROUP BY year, month, quarter
ORDER BY year, month;


-- ============================================================
-- QUERY 4: QUARTERLY PERFORMANCE
-- Business Question: Which quarter is strongest?
-- ============================================================

SELECT
    year,
    quarter,
    COUNT(transaction_id)           AS total_orders,
    ROUND(SUM(net_revenue), 2)      AS quarterly_revenue,
    ROUND(SUM(gross_profit), 2)     AS quarterly_profit,
    ROUND(AVG(gross_margin_pct), 1) AS avg_margin_pct,
    ROUND(AVG(discount_pct)*100, 1) AS avg_discount_pct,

    -- Quarter rank within each year (1 = best revenue quarter)
    RANK() OVER (
        PARTITION BY year
        ORDER BY SUM(net_revenue) DESC
    )                               AS revenue_rank

FROM transactions
WHERE order_status = 'Completed'
GROUP BY year, quarter
ORDER BY year, quarter;


-- ============================================================
-- QUERY 5: DISCOUNT IMPACT ANALYSIS
-- Business Question: How much are discounts actually costing us?
-- ============================================================

SELECT
    year,
    ROUND(SUM(discount_amount), 2)                          AS total_discount_given,
    ROUND(SUM(gross_revenue), 2)                            AS total_gross_revenue,
    ROUND(SUM(net_revenue), 2)                              AS total_net_revenue,

    -- Discount as % of what we COULD have earned
    ROUND(SUM(discount_amount) / SUM(gross_revenue) * 100, 1)
                                                            AS discount_rate_pct,

    -- How many orders had heavy discounts (>=20%)
    SUM(CASE WHEN discount_pct >= 0.20 THEN 1 ELSE 0 END)  AS high_discount_orders,

    -- Revenue lost specifically from heavy discounts
    ROUND(SUM(
        CASE WHEN discount_pct >= 0.20
        THEN discount_amount ELSE 0 END
    ), 2)                                                   AS revenue_lost_heavy_disc,

    -- If we capped discounts at 15% - what would we have earned extra?
    ROUND(SUM(
        CASE WHEN discount_pct > 0.15
        THEN gross_revenue * (discount_pct - 0.15)
        ELSE 0 END
    ), 2)                                                   AS recoverable_revenue

FROM transactions
WHERE order_status = 'Completed'
GROUP BY year
ORDER BY year;