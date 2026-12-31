# SQL practice on your own schema

These are the queries an interviewer is most likely to ask you to write live about this project. All answers have been run against `returns.db` and checked independently in pandas.

**How to use this file**
1. Open `returns.db` in DB Browser for SQLite.
2. Give yourself 10 minutes per question, and write the query **before** opening the solution.
3. Then check against the expected output and say the follow-up answers out loud.

Questions 1 and 2 are README task 7. Questions 3–6 cover the other patterns analyst rounds use: top-N per group, consecutive days, customer-level thresholds, and month-over-month change.

**Schema cheat sheet**

| Object | Columns you need |
|---|---|
| `orders_clean` | order lines after the DQ rules: `order_id, order_date` ('YYYY-MM-DD' text), `article_id, size_code, product_group, quantity, price` (line total), `rrp` (per unit), `voucher_amount, customer_id, payment_method, return_quantity` |
| `v_daily` | `product_group, order_date, units, returned_units` (16 monitored groups) |
| `v_daily_monitor` | `v_daily` plus `return_rate, baseline_rate` (previous 56 days, pooled), `expected_returns, excess_returns, pchart_ucl` |

---

## Q1 (task 7a). Top 3 movers per day
*For each day, list the 3 product groups with the most excess returns. Include each group's return rate, its baseline, and the change from its previous row. Show 2015-09-09.*

<details><summary>Solution</summary>

```sql
WITH m AS (
  SELECT product_group, order_date, units, return_rate, baseline_rate, excess_returns,
         return_rate - LAG(return_rate) OVER (PARTITION BY product_group ORDER BY order_date) AS change_vs_prev_row
  FROM v_daily_monitor
  WHERE baseline_rate IS NOT NULL
), r AS (
  SELECT *, RANK() OVER (PARTITION BY order_date ORDER BY excess_returns DESC) AS rnk
  FROM m
)
SELECT order_date, product_group, units, ROUND(return_rate, 4) AS return_rate,
       ROUND(baseline_rate, 4) AS baseline_rate, ROUND(excess_returns, 1) AS excess_returns,
       ROUND(change_vs_prev_row, 4) AS change_vs_prev_row, rnk
FROM r
WHERE rnk <= 3 AND order_date = '2015-09-09'   -- filter the date AFTER the windows
ORDER BY rnk;
```

**Expected output**

| group | units | return rate | baseline | excess | change | rank |
|---|---|---|---|---|---|---|
| 17 | 411 | 0.5255 | 0.3649 | 66.0 | +0.0427 | 1 |
| 3 | 1,478 | 0.4959 | 0.4657 | 44.7 | −0.0207 | 2 |
| 4 | 229 | 0.6026 | 0.4909 | 25.6 | +0.0166 | 3 |

**Self-check:** without the date filter, this returns 1,746 rows and matches `v_top_movers` exactly. To prove it, run `EXCEPT` in both directions; each should give 0 rows.

**Traps**
- **Filtering the date too early.** If you put `order_date = …` inside `m`, LAG loses its history and the change column comes out NULL.
- **LAG runs after the baseline filter.** On 29 of 8,369 rows the "previous row" is more than a day back, up to 98 days, all in small groups. If you need strictly the previous day, check `julianday(order_date) - julianday(LAG(order_date) OVER w) = 1`.
- **Ranking by excess units favours big groups.** Group 3 is #2 at only +3 pp. To rank by how *unusual* a day was, rank by `(return_rate - baseline_rate) / SE`.

**Likely follow-ups**
- *"Why RANK and not ROW_NUMBER?"* RANK keeps tied groups, so you'd see a 4th row. ROW_NUMBER always returns exactly 3 and breaks ties arbitrarily. DENSE_RANK returns the top 3 *distinct* values.
- *"Is that really day-over-day?"* Not always: see the LAG trap above.
</details>

## Q2 (task 7b). New vs repeat customers
*Label every order line as "new" if it falls on the customer's first order date, and "repeat" otherwise. Report units and return rate by month and cohort from July 2014. Treat Jan–Jun 2014 as history only.*

<details><summary>Solution</summary>

```sql
WITH t AS (
  SELECT order_date, quantity, return_quantity,
         CASE WHEN order_date = MIN(order_date) OVER (PARTITION BY customer_id)
              THEN 'new' ELSE 'repeat' END AS cohort
  FROM orders_clean                        -- window sees ALL history...
)
SELECT substr(order_date, 1, 7) AS month, cohort,
       SUM(quantity) AS units,
       ROUND(1.0 * SUM(return_quantity) / SUM(quantity), 4) AS return_rate
FROM t
WHERE order_date >= '2014-07-01'           -- ...filter only afterwards
GROUP BY month, cohort
ORDER BY month, cohort;
```

**Expected output (selected rows)**

| month | cohort | units | return rate |
|---|---|---|---|
| 2014-07 | new | 48,940 | 0.4946 |
| 2014-07 | repeat | 66,655 | 0.4954 |
| 2015-08 | new | 36,490 | 0.5023 |
| 2015-08 | repeat | 86,575 | 0.5086 |
| 2015-09 | new | 30,932 | 0.5276 |
| 2015-09 | repeat | 84,209 | 0.5346 |

**Traps**
- **Filtering inside the CTE.** Put `WHERE order_date >= '2014-07-01'` inside `t` and everyone first seen in July becomes "new". This is the classic silent bug.
- **The look-back keeps growing.** July 2014 has 6 months of history behind it; September 2015 has 20. So the new-customer share falls partly by construction (42% of units → 27%). Compare cohorts *within* a month, not the new share over time.
- **Several orders on the first day.** Every line on a customer's first day counts as "new" (0.8% of customers have 2–5 orders that day). State that definition when you present it.

**Likely follow-up**
- *"Did new customers cause the September spike?"* No. From August to September both cohorts rose by about 2.5 pp (new +2.5, repeat +2.6), so it isn't a shift in customer mix.
</details>

## Q3. Top 3 articles per group
*For groups 4 and 5 in September 2015, find the 3 articles (with at least 30 units) that have the most excess returns against their group's August return rate.*

<details><summary>Solution</summary>

```sql
WITH grp_aug AS (
  SELECT product_group, 1.0 * SUM(return_quantity) / SUM(quantity) AS aug_rate
  FROM orders_clean
  WHERE order_date >= '2015-08-01' AND order_date < '2015-09-01'   -- half-open range
    AND product_group IN (4, 5)
  GROUP BY product_group
), art_sep AS (
  SELECT product_group, article_id, SUM(quantity) AS units, SUM(return_quantity) AS returned
  FROM orders_clean
  WHERE order_date >= '2015-09-01' AND order_date < '2015-10-01' AND product_group IN (4, 5)
  GROUP BY product_group, article_id
  HAVING SUM(quantity) >= 30
), scored AS (
  SELECT a.*, g.aug_rate, a.returned - a.units * g.aug_rate AS excess
  FROM art_sep a JOIN grp_aug g USING (product_group)
), ranked AS (
  SELECT *, ROW_NUMBER() OVER (PARTITION BY product_group
                               ORDER BY excess DESC, units DESC, article_id) AS rn  -- deterministic tie-break
  FROM scored
)
SELECT product_group, rn, article_id, units, returned,
       ROUND(1.0 * returned / units, 3) AS sep_rate, ROUND(aug_rate, 3) AS group_aug_rate,
       ROUND(excess, 1) AS excess_returns
FROM ranked WHERE rn <= 3 ORDER BY product_group, rn;
```

**Expected output**

| group | rank | article | units | returned | Sep rate | group Aug rate | excess |
|---|---|---|---|---|---|---|---|
| 4 | 1 | i1001165 | 1,028 | 638 | 0.621 | 0.477 | 147.7 |
| 4 | 2 | i1001160 | 599 | 360 | 0.601 | 0.477 | 74.3 |
| 4 | 3 | i1001166 | 417 | 270 | 0.647 | 0.477 | 71.1 |
| 5 | 1 | i1001452 | 787 | 532 | 0.676 | 0.469 | 163.0 |
| 5 | 2 | i1001451 | 558 | 369 | 0.661 | 0.469 | 107.3 |
| 5 | 3 | i1001447 | 369 | 280 | 0.759 | 0.469 | 107.0 |

**The finding.** All six articles are **new launches**, first sold between 29 Aug and 12 Sep 2015 (check with `MIN(order_date)` per article). So "excess against the group's August rate" here mostly measures how often new styles get returned, not existing articles getting worse. That matches the September memo, and it's where your group-4 drill-down should start: size and fit on new launches.

**Traps**
- **ROW_NUMBER without a tie-breaker** gives arbitrary results on ties. Group 5's #2 and #3 differ by only 0.4 units.
- **`BETWEEN '…-01' AND '…-31'` on a TIMESTAMP column** drops the last day after midnight. Use half-open ranges by habit.
- **The INNER JOIN** silently drops any group with no August sales.
</details>

## Q4. Longest runs above baseline (gaps and islands)
*Find the 5 longest runs of consecutive calendar days on which a group's return rate stayed above its baseline.*

<details><summary>Solution</summary>

```sql
WITH above AS (
  SELECT product_group, order_date,
         julianday(order_date) - ROW_NUMBER() OVER (PARTITION BY product_group ORDER BY order_date) AS island
  FROM v_daily_monitor
  WHERE baseline_rate IS NOT NULL AND return_rate > baseline_rate
), runs AS (
  SELECT product_group, MIN(order_date) AS run_start, MAX(order_date) AS run_end, COUNT(*) AS days
  FROM above
  GROUP BY product_group, island
)
SELECT product_group, run_start, run_end, days
FROM runs ORDER BY days DESC, run_start LIMIT 5;
```

**Expected output**

| group | start | end | days |
|---|---|---|---|
| 8 | 2015-09-09 | 2015-09-29 | 21 |
| 5 | 2015-08-31 | 2015-09-17 | 18 |
| 3 | 2014-11-21 | 2014-12-07 | 17 |
| 4 | 2015-09-15 | 2015-09-30 | 16 |
| 7 | 2014-09-27 | 2014-10-10 | 14 |

**Why it works.** Inside a streak, the date and the row number both go up by 1 each row, so their difference stays constant. A gap shifts the difference and starts a new island.

**Traps**
- **Group 4's run ends on the last day of data,** so it's still going. Report it as **16+ days**.
- **"Above baseline" has no noise threshold.** A stricter version uses `return_rate > pchart_ucl`.
- **The rolling baseline includes the run's own days,** so it creeps upward and long runs tend to end on their own.

**In PostgreSQL:** `order_date - CAST(ROW_NUMBER() OVER (...) AS int) AS island`. Subtracting an integer from a date gives a date.
</details>

## Q5. Serial returners
*How many customers ordered at least 10 units in 2015 and returned at least 80% of them? What share of 2015's returned units are theirs?*

<details><summary>Solution</summary>

```sql
WITH c AS (
  SELECT customer_id, SUM(quantity) AS units, SUM(return_quantity) AS returned
  FROM orders_clean
  WHERE order_date >= '2015-01-01'
  GROUP BY customer_id
), f AS (
  SELECT *, CASE WHEN units >= 10 AND 1.0 * returned / units >= 0.8 THEN 1 ELSE 0 END AS serial
  FROM c
)
SELECT SUM(serial) AS serial_customers,
       ROUND(100.0 * AVG(serial), 2) AS pct_of_customers,
       COALESCE(SUM(serial * returned), 0) AS their_returned_units,
       ROUND(100.0 * SUM(serial * returned) / SUM(returned), 1) AS pct_of_returned_units
FROM f;
```

**Expected output:** 5,392 customers (3.10% of 174,024) account for 75,288 returned units (13.4% of 562,651).

**The thresholds drive the answer**

| Rule | Customers flagged |
|---|---|
| ≥ 5 units and ≥ 80% returned | 15,768 |
| **≥ 10 units and ≥ 80% returned** | **5,392** |
| ≥ 10 units and ≥ 90% returned | 2,237 |
| ≥ 20 units and ≥ 80% returned | 1,091 |

Present this as a sensitivity table, not as a single number.

**Traps**
- **"2015" means Jan–Sep** (the data ends 30 Sep), so say "2015 to date".
- **Integer division:** without `1.0 *`, the ratio is 0 in SQLite and PostgreSQL.
- **`SUM(CASE … END)` with no ELSE** returns NULL when nobody is flagged.

**Likely follow-up**
- *"Should we block them?"* Not yet. Heavy returners are often size-bracketers with high kept revenue. Check their net margin first, and try softer levers before blocking: size advice, or a return fee for a small cohort.
</details>

## Q6. Biggest month-over-month rises
*For August and September 2015, rank the groups by their rise in return rate from the previous month. Only count groups with at least 1,000 units in **both** months.*

<details><summary>Solution</summary>

```sql
WITH mth AS (
  SELECT product_group, substr(order_date, 1, 7) AS month,
         SUM(units) AS units, 1.0 * SUM(returned_units) / SUM(units) AS rate
  FROM v_daily
  GROUP BY product_group, month
), chg AS (
  SELECT *, LAG(month) OVER w AS prev_month, LAG(units) OVER w AS prev_units,
         rate - LAG(rate) OVER w AS mom_change
  FROM mth
  WINDOW w AS (PARTITION BY product_group ORDER BY month)
), ranked AS (
  SELECT *, DENSE_RANK() OVER (PARTITION BY month ORDER BY mom_change DESC) AS dr
  FROM chg
  WHERE units >= 1000 AND prev_units >= 1000
    AND prev_month = strftime('%Y-%m', date(month || '-01', '-1 month'))  -- the real previous month
)
SELECT month, product_group, prev_units, units, ROUND(rate, 4) AS rate,
       ROUND(mom_change * 100, 2) AS mom_change_pp, dr
FROM ranked WHERE dr <= 3 AND month IN ('2015-08', '2015-09') ORDER BY month, dr;
```

**Expected output**

| month | group | previous-month units | units | rate | change | rank |
|---|---|---|---|---|---|---|
| 2015-08 | 2 | 9,491 | 9,174 | 0.5625 | +2.44 pp | 1 |
| 2015-08 | 4 | 3,745 | 3,405 | 0.4769 | +1.66 pp | 2 |
| 2015-08 | 1 | 13,657 | 12,055 | 0.5819 | +1.55 pp | 3 |
| 2015-09 | 5 | 3,184 | 5,066 | 0.5809 | +11.20 pp | 1 |
| 2015-09 | 6 | 1,256 | 2,472 | 0.6072 | +9.37 pp | 2 |
| 2015-09 | 4 | 3,405 | 6,154 | 0.5695 | +9.26 pp | 3 |

**Traps**
- **Checking volume in the current month only.** Without `prev_units >= 1000`, August's #1 becomes group 7 at +9.41 pp, measured against a July with just 338 units, which is mostly noise.
- **Filtering before LAG.** Compute LAG first, then filter. Otherwise LAG skips months.
- **LAG compares with the previous *row*, not the previous calendar month.** The `prev_month` check guards against gaps (group 43 has 11 missing months).
- **Volume jumps alongside the September rises** (group 5: 3,184 → 5,066 units). That's consistent with new launches, as in Q3.
</details>

---

## Moving to PostgreSQL / MySQL

| SQLite (here) | PostgreSQL | MySQL 8 |
|---|---|---|
| `substr(order_date,1,7)` | `to_char(order_date,'YYYY-MM')` or `date_trunc('month', order_date)` | `DATE_FORMAT(order_date,'%Y-%m')` |
| `julianday(d) - ROW_NUMBER()` | `d - CAST(ROW_NUMBER() OVER (...) AS int)` | `TO_DAYS(d) - rn` |
| `RANGE BETWEEN 56 PRECEDING ...` on `julianday()` | `RANGE BETWEEN INTERVAL '56 days' PRECEDING AND INTERVAL '1 day' PRECEDING` | rewrite as a self-join or `SUM` over a date-bounded join |
| `1.0 * a / b` | same (numeric); `ROUND(x::float, 4)` errors, so keep it numeric | same |
| `SUM(CASE WHEN … THEN 1 ELSE 0 END)` | `COUNT(*) FILTER (WHERE …)` | keep `SUM(CASE …)` |
