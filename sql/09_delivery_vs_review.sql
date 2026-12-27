-- Business question: Does late delivery hurt customer satisfaction, and does it stop customers coming back?
-- days_late = delivered date - date Olist promised (estimated date), in whole days.
-- 0 or less = on time (arriving ON the promised day counts as on time).
-- 547 orders have 2+ reviews, so we use the AVERAGE score per order.
-- "Bad review" = 1 or 2 stars.

-- How many orders arrive late?
SELECT COUNT(*)                                                                             AS orders,
       SUM(DATEDIFF(order_delivered_customer_date, order_estimated_delivery_date) > 0)       AS late_orders,
       ROUND(100 * AVG(DATEDIFF(order_delivered_customer_date, order_estimated_delivery_date) > 0), 2) AS pct_late
FROM clean_orders;

-- Average review score and % bad reviews, by how late the order was
WITH order_review AS (
    SELECT order_id, AVG(review_score) AS score
    FROM order_reviews
    GROUP BY order_id
),
delivery AS (
    SELECT DATEDIFF(c.order_delivered_customer_date, c.order_estimated_delivery_date) AS days_late,
           r.score
    FROM clean_orders c
    JOIN order_review r ON r.order_id = c.order_id
)
SELECT CASE WHEN days_late <= 0  THEN '1. on time or early'
            WHEN days_late <= 3  THEN '2. 1-3 days late'
            WHEN days_late <= 7  THEN '3. 4-7 days late'
            WHEN days_late <= 14 THEN '4. 8-14 days late'
            ELSE '5. 15+ days late' END        AS delivery,
       COUNT(*)                                 AS orders,
       ROUND(AVG(score), 2)                     AS avg_review,
       ROUND(100 * AVG(score <= 2), 1)          AS pct_bad_reviews
FROM delivery
GROUP BY delivery
ORDER BY delivery;

-- Do customers whose FIRST order was late come back less? (return = order on a later day)
WITH numbered AS (
    SELECT customer_unique_id, order_purchase_timestamp,
           DATEDIFF(order_delivered_customer_date, order_estimated_delivery_date) > 0 AS was_late,
           ROW_NUMBER() OVER (PARTITION BY customer_unique_id ORDER BY order_purchase_timestamp, order_id) AS order_number
    FROM clean_orders
),
per_customer AS (
    SELECT n.customer_unique_id,
           MAX(CASE WHEN n.order_number = 1 THEN n.was_late END) AS first_order_late,
           COUNT(DISTINCT DATE(n.order_purchase_timestamp))      AS shopping_days
    FROM numbered n
    GROUP BY n.customer_unique_id
)
SELECT CASE WHEN first_order_late = 1 THEN 'first order late' ELSE 'first order on time' END AS first_order,
       COUNT(*)                                AS customers,
       ROUND(100 * AVG(shopping_days >= 2), 2) AS repeat_rate_pct
FROM per_customer
GROUP BY first_order;
