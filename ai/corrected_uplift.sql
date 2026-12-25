-- D2: Diwali-week uplift for 2024 by category, on the cleaned weekly table
WITH wk AS (
    SELECT s.category, w.week_no, w.is_festive_week, w.festival_label, SUM(w.weekly_units) AS units
    FROM weekly_demand w
    INNER JOIN sku_master s ON w.sku_id = s.sku_id
    GROUP BY s.category, w.week_no, w.is_festive_week, w.festival_label
),
diwali AS (
    SELECT DISTINCT week_no FROM calendar
    WHERE festival_label = 'Diwali' AND week_start LIKE '2024%'
),
base AS (
    SELECT wk.category, AVG(wk.units) AS base_units, COUNT(*) AS base_weeks
    FROM wk CROSS JOIN diwali
    WHERE wk.week_no BETWEEN diwali.week_no - 12 AND diwali.week_no - 1
      AND wk.is_festive_week = 0
    GROUP BY wk.category
)
SELECT wk.category, wk.week_no, ROUND(wk.units, 0) AS diwali_week_units,
       ROUND(base.base_units, 0) AS base_units, base.base_weeks,
       ROUND(wk.units / base.base_units, 2) AS uplift
FROM wk
INNER JOIN diwali ON wk.week_no = diwali.week_no
INNER JOIN base ON wk.category = base.category
ORDER BY wk.category
