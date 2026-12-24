-- Business question: Of the customers who first bought in a given month, what % bought again 1, 2, 3, 6 and 12 months later?
-- Cohort = the month of a customer's FIRST order.
-- Month N retention = % of the cohort who ordered in the Nth calendar month after their first.
-- Blank (None) = that month is after the data ends (Aug 2018), so we can't know yet.
--
-- Step by step with CTEs:
--   first_order    -> each customer's cohort month
--   activity       -> every order, tagged with "months since first order"
--   cohort_counts  -> customers active per cohort per month number

-- Cohort retention table (% of cohort ordering again N months later)
WITH first_order AS (
    SELECT customer_unique_id,
           DATE_FORMAT(MIN(order_purchase_timestamp), '%Y-%m-01') AS cohort_month
    FROM clean_orders
    GROUP BY customer_unique_id
),
activity AS (
    SELECT f.customer_unique_id, f.cohort_month,
           TIMESTAMPDIFF(MONTH, f.cohort_month,
                         DATE_FORMAT(o.order_purchase_timestamp, '%Y-%m-01')) AS month_number
    FROM first_order f
    JOIN clean_orders o ON o.customer_unique_id = f.customer_unique_id
),
cohort_counts AS (
    SELECT cohort_month, month_number, COUNT(DISTINCT customer_unique_id) AS customers
    FROM activity
    GROUP BY cohort_month, month_number
)
SELECT DATE_FORMAT(cohort_month, '%Y-%m') AS cohort,
       MAX(CASE WHEN month_number = 0 THEN customers END) AS cohort_size,
       -- retention % for month N, but only if month N is inside the data (<= Aug 2018)
       CASE WHEN cohort_month <= '2018-07-01' THEN ROUND(100 * SUM(CASE WHEN month_number = 1  THEN customers ELSE 0 END) / MAX(CASE WHEN month_number = 0 THEN customers END), 2) END AS m1,
       CASE WHEN cohort_month <= '2018-06-01' THEN ROUND(100 * SUM(CASE WHEN month_number = 2  THEN customers ELSE 0 END) / MAX(CASE WHEN month_number = 0 THEN customers END), 2) END AS m2,
       CASE WHEN cohort_month <= '2018-05-01' THEN ROUND(100 * SUM(CASE WHEN month_number = 3  THEN customers ELSE 0 END) / MAX(CASE WHEN month_number = 0 THEN customers END), 2) END AS m3,
       CASE WHEN cohort_month <= '2018-02-01' THEN ROUND(100 * SUM(CASE WHEN month_number = 6  THEN customers ELSE 0 END) / MAX(CASE WHEN month_number = 0 THEN customers END), 2) END AS m6,
       CASE WHEN cohort_month <= '2017-08-01' THEN ROUND(100 * SUM(CASE WHEN month_number = 12 THEN customers ELSE 0 END) / MAX(CASE WHEN month_number = 0 THEN customers END), 2) END AS m12
FROM cohort_counts
WHERE cohort_month BETWEEN '2017-01-01' AND '2018-08-01'
GROUP BY cohort_month
ORDER BY cohort_month;
