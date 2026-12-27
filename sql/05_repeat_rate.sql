-- Business question: What % of customers ever place a second order, and how long until they do?
-- A "customer" is customer_unique_id (the real person), never customer_id.
--
-- NEW: CTE (Common Table Expression)
--   WITH name AS (query) gives a query a name, so the next part can use it like a table.
--   It does the same job as a subquery but reads top to bottom, step by step.
--
-- NEW: ROW_NUMBER() OVER (PARTITION BY person ORDER BY date)
--   Numbers each person's orders 1, 2, 3 ... in date order.
--   PARTITION BY = restart the numbering for every person.

-- Orders placed the same day are usually one shopping trip split into several orders.
-- Repeat rate: 2+ orders at all, vs came back on a LATER DAY (true return visit)
WITH orders_per_customer AS (
    SELECT customer_unique_id,
           COUNT(*)                                     AS orders,
           COUNT(DISTINCT DATE(order_purchase_timestamp)) AS shopping_days
    FROM clean_orders
    GROUP BY customer_unique_id
)
SELECT COUNT(*)                                 AS customers,
       SUM(orders >= 2)                         AS repeat_customers,
       ROUND(100 * AVG(orders >= 2), 2)         AS repeat_rate_pct,
       SUM(shopping_days >= 2)                  AS returned_later_day,
       ROUND(100 * AVG(shopping_days >= 2), 2)  AS true_repeat_rate_pct
FROM orders_per_customer;

-- How many orders do customers place?
WITH orders_per_customer AS (
    SELECT customer_unique_id, COUNT(*) AS orders
    FROM clean_orders
    GROUP BY customer_unique_id
)
SELECT CASE WHEN orders >= 4 THEN '4+' ELSE orders END AS orders_placed,
       COUNT(*)                                      AS customers,
       ROUND(100 * COUNT(*) / SUM(COUNT(*)) OVER (), 2) AS pct_of_customers
FROM orders_per_customer
GROUP BY orders_placed
ORDER BY orders_placed;

-- Days between first and second order (for repeat customers)
WITH numbered AS (
    SELECT customer_unique_id, order_purchase_timestamp,
           ROW_NUMBER() OVER (PARTITION BY customer_unique_id ORDER BY order_purchase_timestamp, order_id) AS order_number
    FROM clean_orders
),
first_two AS (
    SELECT customer_unique_id,
           DATEDIFF(MAX(CASE WHEN order_number = 2 THEN order_purchase_timestamp END),
                    MAX(CASE WHEN order_number = 1 THEN order_purchase_timestamp END)) AS days_to_second
    FROM numbered
    WHERE order_number <= 2
    GROUP BY customer_unique_id
    HAVING COUNT(*) = 2
)
SELECT CASE WHEN days_to_second = 0   THEN '1. same day'
            WHEN days_to_second <= 30  THEN '2. 1-30 days'
            WHEN days_to_second <= 90  THEN '3. 31-90 days'
            WHEN days_to_second <= 180 THEN '4. 91-180 days'
            ELSE '5. 181+ days' END            AS time_to_second_order,
       COUNT(*)                                 AS customers,
       ROUND(100 * COUNT(*) / SUM(COUNT(*)) OVER (), 1) AS pct
FROM first_two
GROUP BY time_to_second_order
ORDER BY time_to_second_order;
