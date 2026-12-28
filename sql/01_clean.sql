-- 01_clean.sql : data-quality rules on orders_raw -> orders_clean.
-- Every rule logs how many rows it touches. Nothing is dropped silently.
-- EXCLUDE rules are written so each row is counted by at most one of them.

DROP TABLE IF EXISTS dq_log;
CREATE TABLE dq_log (rule TEXT, action TEXT, rows_touched INTEGER);

INSERT INTO dq_log
SELECT 'quantity = 0', 'EXCLUDE: no units shipped, so the line has no denominator', COUNT(*)
FROM orders_raw WHERE quantity = 0;

INSERT INTO dq_log
SELECT 'returnQuantity > quantity (quantity > 0)', 'EXCLUDE: impossible line', COUNT(*)
FROM orders_raw WHERE quantity > 0 AND return_quantity > quantity;

INSERT INTO dq_log
SELECT 'productGroup missing', 'EXCLUDE: cannot be assigned to a group', COUNT(*)
FROM orders_raw WHERE quantity > 0 AND return_quantity <= quantity AND product_group IS NULL;

-- A view, not a copy: keeps the database half the size and the rules in one visible place.
DROP VIEW IF EXISTS orders_clean;
CREATE VIEW orders_clean AS
SELECT * FROM orders_raw
WHERE quantity > 0
  AND return_quantity <= quantity
  AND product_group IS NOT NULL;

-- Counted on the KEPT rows only (no flag column: these lines are counted, not marked).
INSERT INTO dq_log
SELECT 'price = 0 (kept rows)', 'KEEP, count only: free items still ship and can be returned. The data dictionary says price should be positive', COUNT(*)
FROM orders_clean WHERE price = 0;

INSERT INTO dq_log
SELECT 'duplicate line, orderID + article + size + colour (kept rows)', 'KEEP, count only: a split line and a true duplicate look the same', COUNT(*) - COUNT(DISTINCT order_id || '|' || article_id || '|' || size_code || '|' || color_code)
FROM orders_clean;

-- Scope rule: groups too small to monitor daily are left out of the monitor (still in orders_clean).
INSERT INTO dq_log
SELECT 'productGroup with < 1,000 units in total', 'EXCLUDE from daily monitor only: too small to monitor daily', COALESCE(SUM(n), 0)
FROM (SELECT COUNT(*) AS n FROM orders_clean GROUP BY product_group HAVING SUM(quantity) < 1000);

-- Speeds up your drill-down queries (group -> article -> size -> payment -> customer).
CREATE INDEX IF NOT EXISTS idx_raw_pg_date ON orders_raw (product_group, order_date);

INSERT INTO dq_log SELECT 'rows in orders_raw', 'total', COUNT(*) FROM orders_raw;
INSERT INTO dq_log SELECT 'rows in orders_clean', 'total', COUNT(*) FROM orders_clean;
