-- B3: Which 3 SKUs of each category carry the most forecast value over the 4 weeks?
WITH sku_value AS (
    SELECT s.category,
           f.sku_id,
           s.sku_name,
           SUM(f.forecast_units) AS units_4w,
           SUM(f.value_inr) AS value_4w
    FROM forecast_next4w f
    INNER JOIN sku_master s ON f.sku_id = s.sku_id
    GROUP BY s.category, f.sku_id, s.sku_name
),
ranked AS (
    SELECT *,
           RANK() OVER (PARTITION BY category ORDER BY value_4w DESC) AS category_rank,
           value_4w / SUM(value_4w) OVER (PARTITION BY category) AS share
    FROM sku_value
)
SELECT category, category_rank, sku_id, sku_name,
       ROUND(units_4w, 0) AS units_4w,
       ROUND(value_4w, 0) AS value_4w_inr,
       ROUND(100.0 * share, 1) AS share_of_category_pct
FROM ranked
WHERE category_rank <= 3
ORDER BY category, category_rank;
