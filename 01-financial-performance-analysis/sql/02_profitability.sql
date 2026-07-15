-- ============================================================
-- NEXORA RETAIL GROUP - PROFITABILITY DEEP DIVE
-- Author: Jubril
-- Description: Where exactly is profit being made and lost?
-- ============================================================


-- ============================================================
-- QUERY 1: PROFITABILITY BY PRODUCT CATEGORY
-- Business Question: Which category drives profit?
-- ============================================================

SELECT
    category,
    year,
    COUNT(transaction_id)                               AS orders,
    ROUND(SUM(net_revenue), 2)                          AS net_revenue,
    ROUND(SUM(gross_profit), 2)                         AS gross_profit,
    ROUND(SUM(gross_profit) / SUM(net_revenue) * 100, 1)AS gross_margin_pct,
    ROUND(AVG(discount_pct) * 100, 1)                   AS avg_discount_pct,
    ROUND(SUM(discount_amount), 2)                      AS total_discounts,

    -- Profit rank among categories per year
    RANK() OVER (
        PARTITION BY year
        ORDER BY SUM(gross_profit) DESC
    )                                                   AS profit_rank

FROM transactions
WHERE order_status = 'Completed'
GROUP BY category, year
ORDER BY year, profit_rank;


-- ============================================================
-- QUERY 2: PRODUCT-LEVEL PROFITABILITY
-- Business Question: Which specific products make us money?
-- ============================================================

SELECT
    p.category,
    p.product_name,
    p.unit_price                                          AS list_price,
    p.unit_cost                                           AS standard_cost,
    p.margin_pct                                          AS standard_margin_pct,
    COUNT(t.transaction_id)                               AS times_sold,
    SUM(t.quantity)                                       AS units_sold,
    ROUND(SUM(t.net_revenue), 2)                          AS total_revenue,
    ROUND(SUM(t.gross_profit), 2)                         AS total_profit,
    ROUND(SUM(t.gross_profit) / SUM(t.net_revenue)*100,1) AS actual_margin_pct,

    -- Standard margin vs actual margin (shows discount impact)
    ROUND(
        p.margin_pct -
        (SUM(t.gross_profit) / SUM(t.net_revenue) * 100)
    , 1)                                                  AS margin_erosion_pct,

    ROUND(AVG(t.discount_pct) * 100, 1)                   AS avg_discount_pct,

    -- Overall profit rank
    RANK() OVER (
        ORDER BY SUM(t.gross_profit) DESC
    )                                                     AS profit_rank

FROM transactions t
JOIN products p
    ON t.product_id = p.product_id
WHERE t.order_status = 'Completed'
GROUP BY p.product_id, p.category, p.product_name,
         p.unit_price, p.unit_cost, p.margin_pct
ORDER BY total_profit DESC;


-- ============================================================
-- QUERY 3: REGIONAL PROFITABILITY
-- Business Question: Which regions are most profitable?
-- ============================================================

SELECT
    region,
    year,
    COUNT(DISTINCT customer_id)                          AS unique_customers,
    COUNT(transaction_id)                                AS total_orders,
    ROUND(SUM(net_revenue), 2)                           AS net_revenue,
    ROUND(SUM(gross_profit), 2)                          AS gross_profit,
    ROUND(SUM(gross_profit)/SUM(net_revenue)*100, 1)     AS gross_margin_pct,
    ROUND(AVG(discount_pct)*100, 1)                      AS avg_discount_pct,

    -- Revenue per order
    ROUND(SUM(net_revenue) / COUNT(transaction_id), 2)   AS revenue_per_order,

    -- Profit per order
    ROUND(SUM(gross_profit) / COUNT(transaction_id), 2)  AS profit_per_order,

    -- Region rank within year
    RANK() OVER (
        PARTITION BY year
        ORDER BY SUM(gross_profit) DESC
    )                                                    AS regional_rank

FROM transactions
WHERE order_status = 'Completed'
GROUP BY region, year
ORDER BY year, regional_rank;


-- ============================================================
-- QUERY 4: CUSTOMER SEGMENT PROFITABILITY
-- Business Question: Are our biggest customers actually profitable?
-- ============================================================

SELECT
    segment,
    year,
    COUNT(DISTINCT customer_id)                             AS unique_customers,
    COUNT(transaction_id)                                   AS total_orders,
    ROUND(SUM(net_revenue), 2)                              AS net_revenue,
    ROUND(SUM(gross_profit), 2)                             AS gross_profit,
    ROUND(SUM(gross_profit) / SUM(net_revenue) * 100, 1)   AS gross_margin_pct,
    ROUND(AVG(discount_pct) * 100, 1)                      AS avg_discount_pct,

    -- Average order value
    ROUND(SUM(net_revenue) / COUNT(transaction_id), 2)      AS avg_order_value,

    -- Revenue per customer
    ROUND(SUM(net_revenue) / COUNT(DISTINCT customer_id), 2)AS revenue_per_customer,

    -- Segment revenue share of total year revenue
    ROUND(
        SUM(net_revenue) / SUM(SUM(net_revenue)) OVER (
            PARTITION BY year
        ) * 100
    , 1)                                                    AS revenue_share_pct

FROM transactions
WHERE order_status = 'Completed'
GROUP BY segment, year
ORDER BY year, net_revenue DESC;


-- ============================================================
-- QUERY 5: SALES REP PERFORMANCE
-- Business Question: Which reps generate profit vs just revenue?
-- ============================================================

SELECT
    sales_rep,
    manager,
    region,
    COUNT(transaction_id)                                AS total_orders,
    ROUND(SUM(net_revenue), 2)                           AS total_revenue,
    ROUND(SUM(gross_profit), 2)                          AS total_profit,
    ROUND(SUM(gross_profit)/SUM(net_revenue)*100, 1)     AS gross_margin_pct,
    ROUND(AVG(discount_pct)*100, 1)                      AS avg_discount_given,

    -- Revenue rank among all reps
    RANK() OVER (ORDER BY SUM(net_revenue) DESC)         AS revenue_rank,

    -- Profit rank among all reps (might differ from revenue rank!)
    RANK() OVER (ORDER BY SUM(gross_profit) DESC)        AS profit_rank,

    -- Rank difference: negative means giving too many discounts
    RANK() OVER (ORDER BY SUM(net_revenue) DESC) -
    RANK() OVER (ORDER BY SUM(gross_profit) DESC)        AS rank_difference

FROM transactions
WHERE order_status = 'Completed'
GROUP BY sales_rep, manager, region
ORDER BY total_profit DESC;