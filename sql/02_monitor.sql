-- 02_monitor.sql : daily product-group monitor (productGroup stands in for Myntra's "BT").
-- Return % = returned units / units ordered that day. DMC has no return date, so every
-- return is attributed to its ORDER date and all cohorts are fully mature (no return lag here).
-- Same defaults as the Excel Params sheet: 56-day baseline, 3 sigma, baseline needs >= 500 units.

DROP VIEW IF EXISTS v_daily;
CREATE VIEW v_daily AS
SELECT product_group, order_date,
       SUM(quantity)        AS units,
       SUM(return_quantity) AS returned_units
FROM orders_clean
WHERE product_group IN (SELECT product_group FROM orders_clean
                        GROUP BY product_group HAVING SUM(quantity) >= 1000)
GROUP BY product_group, order_date;

-- Baseline = pooled return % of the same group over the previous 56 days (today excluded).
-- RANGE on julianday() counts calendar days, so days with no sales don't stretch the window.
DROP VIEW IF EXISTS v_daily_monitor;
CREATE VIEW v_daily_monitor AS
WITH w AS (
  SELECT *,
         SUM(units)          OVER win AS base_units,
         SUM(returned_units) OVER win AS base_returned
  FROM v_daily
  WINDOW win AS (PARTITION BY product_group ORDER BY julianday(order_date)
                 RANGE BETWEEN 56 PRECEDING AND 1 PRECEDING)
), b AS (
  -- No baseline until a full 56-day window exists (warm-up) and it holds at least 500 units.
  SELECT *, CASE WHEN base_units >= 500
                  AND julianday(order_date) >= (SELECT julianday(MIN(order_date)) FROM v_daily) + 56
                 THEN 1.0 * base_returned / base_units END AS baseline_rate
  FROM w
)
SELECT product_group, order_date, units, returned_units,
       1.0 * returned_units / units                                   AS return_rate,
       baseline_rate,
       units * baseline_rate                                          AS expected_returns,
       returned_units - units * baseline_rate                         AS excess_returns,  -- the "spike size" in units
       baseline_rate + 3 * sqrt(baseline_rate * (1 - baseline_rate) / units) AS pchart_ucl  -- one-sided upper limit
FROM b;

-- Top 3 groups per day by excess returns (quiet days included, so excess can be negative).
-- change_vs_prev_day = vs this group's previous ROW: its latest earlier date with sales and a baseline.
-- Usually yesterday; can be days or weeks back for small groups.
-- Interview practice: be able to write this from memory (RANK + LAG + CTE).
DROP VIEW IF EXISTS v_top_movers;
CREATE VIEW v_top_movers AS
WITH m AS (
  SELECT *, LAG(return_rate) OVER (PARTITION BY product_group ORDER BY order_date) AS prev_rate
  FROM v_daily_monitor
  WHERE baseline_rate IS NOT NULL
), r AS (
  SELECT order_date, product_group, units, return_rate, baseline_rate, excess_returns,
         return_rate - prev_rate AS change_vs_prev_day,
         RANK() OVER (PARTITION BY order_date ORDER BY excess_returns DESC) AS rnk
  FROM m
)
SELECT * FROM r WHERE rnk <= 3;

-- Weekly group totals (Monday-start weeks) for the mix-vs-rate exercise.
DROP VIEW IF EXISTS v_weekly;
CREATE VIEW v_weekly AS
SELECT date(order_date, '-6 days', 'weekday 1') AS week_start,
       product_group,
       SUM(units)          AS units,
       SUM(returned_units) AS returned_units
FROM v_daily
GROUP BY week_start, product_group;
