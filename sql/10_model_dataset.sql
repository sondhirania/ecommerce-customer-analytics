-- Business question: What did each customer's FIRST order look like, and did they come back within 180 days?
-- One row per customer = the input table for the Phase 4 model.
--
-- Target (returned_180d) = 1 if the customer placed another order on a LATER DAY
--   within 180 days of their first order, else 0.
-- Why a fixed 180-day window? Everyone gets the same amount of time to come back.
--   Without it, a customer who first bought in Aug 2018 would look "lost" only
--   because the data ends a few days later.
-- So we keep only first orders from Jan 2017 to Feb 2018: each has a full 180 days
--   of data after it (the data ends 29 Aug 2018).
-- Features use ONLY the first order, so nothing from the future leaks in.

-- Model dataset: first-order features + did they return within 180 days
WITH numbered AS (
    SELECT c.*,
           ROW_NUMBER() OVER (PARTITION BY customer_unique_id
                              ORDER BY order_purchase_timestamp, order_id) AS order_number
    FROM clean_orders c
),
first_order AS (
    SELECT * FROM numbered WHERE order_number = 1
),
returned AS (
    SELECT f.customer_unique_id,
           MAX(DATE(o.order_purchase_timestamp) > DATE(f.order_purchase_timestamp)
               AND o.order_purchase_timestamp < f.order_purchase_timestamp + INTERVAL 180 DAY) AS returned_180d,
           -- orders placed on the first shopping day (known by the end of that day)
           CAST(SUM(DATE(o.order_purchase_timestamp) = DATE(f.order_purchase_timestamp)) AS SIGNED) AS first_day_orders
    FROM first_order f
    JOIN clean_orders o ON o.customer_unique_id = f.customer_unique_id
    GROUP BY f.customer_unique_id
),
review AS (
    SELECT order_id, AVG(review_score) AS review_score
    FROM order_reviews
    GROUP BY order_id
),
payment AS (
    -- main payment type = the payment that covered the most money
    SELECT order_id, payment_type, max_installments
    FROM (SELECT order_id, payment_type,
                 MAX(payment_installments) OVER (PARTITION BY order_id) AS max_installments,
                 ROW_NUMBER() OVER (PARTITION BY order_id ORDER BY payment_value DESC, payment_sequential) AS rn
          FROM order_payments) p
    WHERE rn = 1
),
category AS (
    -- main category = category of the most expensive item in the order
    SELECT order_id, category
    FROM (SELECT i.order_id,
                 COALESCE(t.product_category_name_english, p.product_category_name, 'unknown') AS category,
                 ROW_NUMBER() OVER (PARTITION BY i.order_id ORDER BY i.price DESC, i.order_item_id) AS rn
          FROM order_items i
          JOIN products p ON p.product_id = i.product_id
          LEFT JOIN category_translation t ON t.product_category_name = p.product_category_name) x
    WHERE rn = 1
)
SELECT f.customer_unique_id,
       DATE(f.order_purchase_timestamp)                                          AS first_order_date,
       f.customer_state                                                          AS state,
       f.order_value,
       f.freight_value,
       f.items,
       ret.first_day_orders,
       DATEDIFF(f.order_delivered_customer_date, f.order_purchase_timestamp)     AS delivery_days,
       DATEDIFF(f.order_delivered_customer_date, f.order_estimated_delivery_date) AS days_late,
       r.review_score,
       pay.payment_type,
       pay.max_installments                                                      AS installments,
       cat.category,
       ret.returned_180d
FROM first_order f
JOIN returned ret     ON ret.customer_unique_id = f.customer_unique_id
LEFT JOIN review r    ON r.order_id = f.order_id
LEFT JOIN payment pay ON pay.order_id = f.order_id
LEFT JOIN category cat ON cat.order_id = f.order_id
WHERE f.order_purchase_timestamp >= '2017-01-01'
  AND f.order_purchase_timestamp <  '2018-03-01'
ORDER BY first_order_date, customer_unique_id;   -- 2nd column breaks ties, so every run returns rows in the same order
