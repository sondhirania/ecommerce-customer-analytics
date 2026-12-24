-- Builds clean_orders: the one table every later analysis uses.
-- Run: python scripts/run_sql.py sql/03_clean_orders.sql
--
-- Cleaning rules (from the results of 02_data_quality.sql):
--   * keep only delivered orders that have a delivery date
--     (cancelled, unavailable and still-in-transit orders aren't completed sales)
--   * keep only orders that have items (775 orders have none)
--   * attach customer_unique_id, the real person, for repeat-customer analysis
--   * order_value = sum of item prices + freight for that order
-- A VIEW is a saved query: it looks like a table but always reads the latest data.

-- Step 1: Create the view
CREATE OR REPLACE VIEW clean_orders AS
SELECT o.order_id,
       c.customer_unique_id,
       c.customer_state,
       o.order_purchase_timestamp,
       o.order_delivered_customer_date,
       o.order_estimated_delivery_date,
       i.items,
       i.product_value,
       i.freight_value,
       i.product_value + i.freight_value AS order_value
FROM orders o
JOIN customers c ON o.customer_id = c.customer_id
JOIN (SELECT order_id,
             COUNT(*)           AS items,
             SUM(price)         AS product_value,
             SUM(freight_value) AS freight_value
      FROM order_items
      GROUP BY order_id) i ON o.order_id = i.order_id
WHERE o.order_status = 'delivered'
  AND o.order_delivered_customer_date IS NOT NULL;

-- Step 2: How many orders and customers are left?
SELECT COUNT(*)                           AS orders,
       COUNT(DISTINCT customer_unique_id) AS customers,
       ROUND(SUM(order_value), 2)         AS total_value
FROM clean_orders;
