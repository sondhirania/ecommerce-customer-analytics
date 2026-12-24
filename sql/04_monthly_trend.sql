-- Business question: How are orders, revenue and average order value (AOV) changing month by month?
-- Revenue = item prices + freight, from clean_orders (delivered orders only).
-- Only full months: Jan 2017 to Aug 2018 (other months have almost no orders).
--
-- NEW: window function LAG()
--   A normal aggregate (SUM, COUNT) squashes rows into one.
--   A window function (anything with OVER) looks at OTHER rows but keeps every row.
--   LAG(x) OVER (ORDER BY month) = the value of x in the previous month,
--   which lets us compute month-over-month growth on the same row.

-- Monthly orders, revenue, AOV and revenue growth vs previous month
SELECT DATE_FORMAT(order_purchase_timestamp, '%Y-%m') AS month,
       COUNT(*)                                       AS orders,
       ROUND(SUM(order_value))                        AS revenue,
       ROUND(AVG(order_value), 2)                     AS avg_order_value,
       ROUND(100 * (SUM(order_value) / LAG(SUM(order_value)) OVER (ORDER BY DATE_FORMAT(order_purchase_timestamp, '%Y-%m')) - 1), 1) AS revenue_growth_pct
FROM clean_orders
WHERE order_purchase_timestamp >= '2017-01-01'
  AND order_purchase_timestamp <  '2018-09-01'
GROUP BY month
ORDER BY month;
