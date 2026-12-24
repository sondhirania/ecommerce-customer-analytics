-- Business question: Which product categories bring in the most revenue?
-- Revenue here = item price only (freight is a delivery cost, not a product sale).
-- SUM(revenue) OVER () = total revenue of ALL categories, shown on every row,
-- so each row can divide by it to get its share. Adding ORDER BY inside OVER
-- turns it into a running total (cumulative share).
-- Categories with no English name keep the Portuguese name, NULL becomes 'unknown'.

-- Top 15 categories by revenue, with share and cumulative share of total
WITH category_revenue AS (
    SELECT COALESCE(t.product_category_name_english, p.product_category_name, 'unknown') AS category,
           COUNT(DISTINCT i.order_id) AS orders,
           SUM(i.price)               AS revenue
    FROM order_items i
    JOIN clean_orders c ON c.order_id = i.order_id
    JOIN products p     ON p.product_id = i.product_id
    LEFT JOIN category_translation t ON t.product_category_name = p.product_category_name
    GROUP BY category
)
SELECT category,
       orders,
       ROUND(revenue)                                                       AS revenue,
       ROUND(100 * revenue / SUM(revenue) OVER (), 2)                       AS pct_of_revenue,
       ROUND(100 * SUM(revenue) OVER (ORDER BY revenue DESC) / SUM(revenue) OVER (), 1) AS cumulative_pct
FROM category_revenue
ORDER BY revenue DESC
LIMIT 15;
