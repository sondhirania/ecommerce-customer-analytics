-- Business question: Which Brazilian states bring in the most revenue, and do their customers come back more?
-- Revenue = item prices + freight (order_value). States use the 2-letter code (SP = São Paulo).
-- Repeat rate per state = % of that state's customers with orders on 2+ different days.

-- Revenue, customers, AOV and repeat rate by state
WITH per_customer AS (
    SELECT customer_state,
           customer_unique_id,
           COUNT(*)                                       AS orders,
           COUNT(DISTINCT DATE(order_purchase_timestamp)) AS shopping_days,
           SUM(order_value)                               AS value
    FROM clean_orders
    GROUP BY customer_state, customer_unique_id
)
SELECT customer_state                                  AS state,
       COUNT(*)                                        AS customers,
       SUM(orders)                                     AS orders,
       ROUND(SUM(value))                               AS revenue,
       ROUND(100 * SUM(value) / SUM(SUM(value)) OVER (), 2) AS pct_of_revenue,
       ROUND(SUM(value) / SUM(orders), 2)              AS avg_order_value,
       ROUND(100 * AVG(shopping_days >= 2), 2)         AS repeat_rate_pct
FROM per_customer
GROUP BY customer_state
ORDER BY revenue DESC;
