-- Data quality checks. Run: python scripts/run_sql.py sql/02_data_quality.sql
-- Each check starts with a comment that says what it looks for.

-- Check 1: Row count of every table (should match the CSVs)
SELECT 'customers' AS table_name, COUNT(*) AS row_count FROM customers
UNION ALL SELECT 'orders', COUNT(*) FROM orders
UNION ALL SELECT 'order_items', COUNT(*) FROM order_items
UNION ALL SELECT 'order_payments', COUNT(*) FROM order_payments
UNION ALL SELECT 'order_reviews', COUNT(*) FROM order_reviews
UNION ALL SELECT 'products', COUNT(*) FROM products;

-- Check 2: Missing dates in orders (COUNT(column) skips NULLs)
SELECT COUNT(*) - COUNT(order_approved_at)             AS no_approval_date,
       COUNT(*) - COUNT(order_delivered_carrier_date)  AS no_carrier_date,
       COUNT(*) - COUNT(order_delivered_customer_date) AS no_delivery_date
FROM orders;

-- Check 3: Order status: how many cancelled or unavailable?
SELECT order_status, COUNT(*) AS orders,
       ROUND(100 * COUNT(*) / (SELECT COUNT(*) FROM orders), 2) AS pct
FROM orders
GROUP BY order_status
ORDER BY orders DESC;

-- Check 4: Date range of purchases
SELECT MIN(order_purchase_timestamp) AS first_order,
       MAX(order_purchase_timestamp) AS last_order
FROM orders;

-- Check 5: Orders per month (are the first and last months complete?)
SELECT DATE_FORMAT(order_purchase_timestamp, '%Y-%m') AS month, COUNT(*) AS orders
FROM orders
GROUP BY month
ORDER BY month;

-- Check 6: Status and delivery date disagree
SELECT SUM(order_status = 'delivered' AND order_delivered_customer_date IS NULL)      AS delivered_but_no_date,
       SUM(order_status <> 'delivered' AND order_delivered_customer_date IS NOT NULL) AS not_delivered_but_has_date
FROM orders;

-- Check 7: Impossible dates (delivered before it was bought)
SELECT COUNT(*) AS delivered_before_purchase
FROM orders
WHERE order_delivered_customer_date < order_purchase_timestamp;

-- Check 8: Orders missing items, payments or reviews
SELECT SUM(order_id NOT IN (SELECT order_id FROM order_items))    AS no_items,
       SUM(order_id NOT IN (SELECT order_id FROM order_payments)) AS no_payment,
       SUM(order_id NOT IN (SELECT order_id FROM order_reviews))  AS no_review
FROM orders;

-- Check 9: Orders with more than one review
SELECT COUNT(*) AS orders_with_2plus_reviews
FROM (SELECT order_id FROM order_reviews GROUP BY order_id HAVING COUNT(*) > 1) AS t;

-- Check 10: Zero or negative money values
SELECT (SELECT COUNT(*) FROM order_items WHERE price <= 0)            AS bad_prices,
       (SELECT COUNT(*) FROM order_payments WHERE payment_value <= 0) AS zero_payments;

-- Check 11: Products with no category, or a category with no English name
SELECT SUM(p.product_category_name IS NULL)                                      AS no_category,
       SUM(p.product_category_name IS NOT NULL AND t.product_category_name IS NULL) AS no_translation
FROM products p
LEFT JOIN category_translation t ON p.product_category_name = t.product_category_name;

-- Check 12: The customer_id trap: one person, many customer_ids
SELECT COUNT(DISTINCT customer_id)        AS customer_ids,
       COUNT(DISTINCT customer_unique_id) AS real_customers
FROM customers;

-- Check 13: How many real customers ordered more than once?
SELECT SUM(orders = 1) AS one_order, SUM(orders >= 2) AS two_plus_orders,
       ROUND(100 * SUM(orders >= 2) / COUNT(*), 2) AS pct_repeat
FROM (SELECT c.customer_unique_id, COUNT(*) AS orders
      FROM orders o JOIN customers c ON o.customer_id = c.customer_id
      GROUP BY c.customer_unique_id) AS per_person;
