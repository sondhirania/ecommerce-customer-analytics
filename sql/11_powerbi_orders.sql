-- Business question: one clean row per order for the Power BI dashboard.
-- Used by scripts/export_powerbi.py, which saves it as outputs/orders.csv.
-- Same rules as earlier phases: clean_orders only, average review per order,
-- main payment type = biggest payment, main category = most expensive item,
-- late = delivered on a later DAY than promised.

-- Orders table for Power BI
WITH review AS (
    SELECT order_id, AVG(review_score) AS review_score
    FROM order_reviews
    GROUP BY order_id
),
payment AS (
    SELECT order_id, payment_type
    FROM (SELECT order_id, payment_type,
                 ROW_NUMBER() OVER (PARTITION BY order_id ORDER BY payment_value DESC, payment_sequential) AS rn
          FROM order_payments) p
    WHERE rn = 1
),
category AS (
    SELECT order_id, category
    FROM (SELECT i.order_id,
                 COALESCE(t.product_category_name_english, p.product_category_name, 'unknown') AS category,
                 ROW_NUMBER() OVER (PARTITION BY i.order_id ORDER BY i.price DESC, i.order_item_id) AS rn
          FROM order_items i
          JOIN products p ON p.product_id = i.product_id
          LEFT JOIN category_translation t ON t.product_category_name = p.product_category_name) x
    WHERE rn = 1
)
SELECT c.order_id,
       c.customer_unique_id,
       DATE(c.order_purchase_timestamp)                                          AS purchase_date,
       c.customer_state                                                          AS state,
       c.order_value,
       c.product_value,
       c.freight_value,
       c.items,
       DATEDIFF(c.order_delivered_customer_date, c.order_purchase_timestamp)     AS delivery_days,
       DATEDIFF(c.order_delivered_customer_date, c.order_estimated_delivery_date) AS days_late,
       CAST(DATEDIFF(c.order_delivered_customer_date, c.order_estimated_delivery_date) > 0 AS SIGNED) AS is_late,
       CASE WHEN DATEDIFF(c.order_delivered_customer_date, c.order_estimated_delivery_date) <= 0  THEN '1. On time'
            WHEN DATEDIFF(c.order_delivered_customer_date, c.order_estimated_delivery_date) <= 3  THEN '2. 1-3 days late'
            WHEN DATEDIFF(c.order_delivered_customer_date, c.order_estimated_delivery_date) <= 7  THEN '3. 4-7 days late'
            WHEN DATEDIFF(c.order_delivered_customer_date, c.order_estimated_delivery_date) <= 14 THEN '4. 8-14 days late'
            ELSE '5. 15+ days late' END                                         AS delivery_bucket,
       r.review_score,
       pay.payment_type,
       cat.category,
       CAST(c.order_purchase_timestamp >= '2017-01-01' AND c.order_purchase_timestamp < '2018-09-01' AS SIGNED) AS in_full_month
FROM clean_orders c
LEFT JOIN review r     ON r.order_id = c.order_id
LEFT JOIN payment pay  ON pay.order_id = c.order_id
LEFT JOIN category cat ON cat.order_id = c.order_id
ORDER BY purchase_date, order_id;
