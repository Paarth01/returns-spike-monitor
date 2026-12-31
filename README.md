# Returns-Spike Monitor (MVP)

**Business question.** Return spikes for a single business type (BT) are only noticed in monthly reviews.
- What daily rule catches a real spike early without flooding category managers with alarms?
- Once a spike is flagged, how do we trace it to a cause and an owner?

> Data: Data Mining Cup 2016. These are real order lines from a European online fashion retailer: prices are in €, and the country is not stated. They run from Jan 2014 to Sep 2015, and about 52% of units are returned.
> - Source used: [ISU-DMC/dmc2016](https://github.com/ISU-DMC/dmc2016) (data dictionary: `task/features.pdf`). Mirror: [Kaggle](https://www.kaggle.com/datasets/oscarm524/predicting-returns-of-discounted-articles-sales).
> - **This is not Myntra data.** `productGroup` stands in for BT.

**Interactive dashboard:** [open it live on GitHub Pages](https://paarth01.github.io/returns-spike-monitor/dashboard.html), or download [`dashboard.html`](dashboard.html) and open it locally; it works offline. Move the sensitivity k, the noise correction, the weekday adjustment and the minimums, and every alarm is recomputed in the page from the daily data. At the memo's settings it shows the 16 alarms and checks 49 figures against this README and the memos; other settings are illustrations.

## Findings
**Memos:**
- [September 2015: 10 return alarms, one platform-wide rise, four changes to the monitor](memo_sep2015_returns.md)
- [Return-spike alarm: keep the limit at k = 3, and what to do when it fires](memo_thresholds.md)
- [Evidence pack: product group 4, the most-flagged group](evidence_group4.md). Repeat flags track launch and full-price mix plus a winter season. Two product hotspots: article i1001165 in colour 1111 is returned 72.6% of the time, against 56.3% for its other colours; article i1001148 is returned 76.2% across every size and colour. A third, i1001158, is borderline and on watch.

- **Weekday effect.** 7 of the monitor's first 18 alarms (Jan–Sep 2015) fell on Sundays, which normally run higher. Adjusting the baseline with a weekday factor (estimated on 2014 data) removed 5 of them and surfaced 3 weekday alarms, taking alarms from 18 to 16. All 3 new alarms are marginal: they clear their limit by 0.06 to 0.34 pp. `alarm_counts.py` reproduces this.
- **One event, not ten problems.** 10 of the 16 alarms came in September 2015, across 6 groups. Return % rose from 50.7% of August orders to 53.3% of September orders (+2.59 pp):
  - new styles ≈ 1.0 pp;
  - the usual August → September rise, 0.61 pp;
  - fewer zero-price items, 0.25 pp;
  - **0.72 pp unexplained**, which would need return reasons and return dates.
- **Recommended monitor changes:**
  - when 3 or more groups flag within 7 days, open one platform review;
  - show last year's same weeks next to every alarm;
  - track new styles separately;
  - report return % on paid items only.

## Monitoring cadence (task 2)
**A daily alarm only catches big one-day spikes. Sustained rises need a weekly review, and the smallest groups shouldn't raise alarms at all.** The two columns below test different things:
- **Daily:** how big a rise must be on a *single day* to fire the alarm.
- **Weekly:** how big a rise must be if it lasts a *whole week*.

A one-day spike moves its week by only about a seventh, so each layer catches what the other misses. Both columns show the rise caught about 80% of the time, at average volume. The weekly figures are calibrated on 2014.

| Group | Units/day | One-day spike caught (daily) | Week-long rise caught (weekly) | Cadence |
|---|---|---|---|---|
| 3 | 1,411 | 7.5 pp | 3.4 pp | daily alarm + weekly review |
| 8 | 508 | 10.5 | 4.6 | daily + weekly |
| 1 | 318 | 12.6 | 5.5 | daily + weekly |
| 2 | 320 | 12.9 | 5.1 | daily + weekly |
| 17 | 246 | 13.8 | 6.8 | daily + weekly |
| 4 | 180 | 16.9 | 7.9 | daily + weekly |
| 13 | 156 | 16.7 | 7.4 | daily + weekly |
| 5 | 129 | 18.6 | 7.4 | daily + weekly |
| 9 | 115 | 18.9 | 7.9 | daily + weekly |
| 14 | 70 | 22.7 | 10.2 | daily + weekly (big shifts only) |
| 7 | 64 | 23.8 | 10.4 | daily + weekly (big shifts only) |
| 6 | 58 | 30.5 | 13.0 | daily + weekly (big shifts only) |
| 45 | 23 | n/a | 12.8 (base rate 9.7%, so only a doubling shows) | monthly ranking, no alarms |
| 15 | 19 | n/a | 21.3 | monthly ranking, no alarms |
| 50 | 13 | n/a | 20.7 | monthly ranking, no alarms |
| 43 | 17 (on sale days) | n/a | 23.6 | monthly ranking, no alarms |

**How to read it**
- **Weekly is the main layer for sustained rises.** It is about 2–2.5× more sensitive than daily for the same group. The target used here is to catch a sustained rise of 10 pp or less 80% of the time. Nine groups meet it. Groups 14, 7 and 6 are borderline: group 6 rose +9.4 pp from August to September and was never flagged weekly.
- **Keep the daily alarm as a backstop for bursts.** Group 17's spike on 8–9 Sep 2015 was flagged daily (5.8σ) but missed weekly (2.2σ).
- **The four smallest groups raise no alarms.** A week of their volume shows only a doubling, or a rise of 20 pp or more. Rank them monthly by excess returns per 100 units instead.
- **"No alarm" means something different for each group.** For group 3 it means "no rise above about 3–4 pp". For group 6 it means "nothing above about 13 pp". A dashboard should show this number next to each group.

**What a weekly rule would have done in September 2015:**
- caught groups 4 and 5 in all 4 weeks;
- caught groups 8 and 9 once each;
- never caught groups 6, 17, 13, 7, 1, 2 or 3.

So weekly monitoring alone would **not** have caught the platform-wide +2.6 pp rise. That needs the platform-level, same-weeks-last-year view in the [memo](memo_sep2015_returns.md).

**Caveats**
- **Weekly σ_z is estimated from only 43 weeks** (±0.13). It is clearly higher than daily σ_z only for groups 3, 17, 4 and 45.
- **2015 was noisier for groups 3, 8 and 2.** Their weekly figures would be about 4.2, 7.0 and 7.3 pp.
- **Weekly flags cluster at season changes,** so check each one against the same weeks last year.
- **The formula (k + 0.84) × σ_z × SE is slightly optimistic for low-return groups.** For group 45 the true figure is about 14 pp.

## Three questions I answered first
1. **Which charter am I targeting, and why?**
   - **Returns.** This project follows its brief: a daily baseline per BT, a spike threshold, a drill-down by reason and cohort, evidence packs, and an action tracker.
   - The team assigns charters, so the [memos](memo_thresholds.md) also cover what both charters need: explaining a finding to a category manager, and agreeing who owns each fix.
2. **Which metric would show this works, and what value counts as success?**
   - **The metric: alarms that lead somewhere, at a volume the team can handle.** That means the share of escalated alarms that end in a fix or a documented cause.
   - **Proposed target:** at least half of escalated alarms, at no more than about 2 alarms per analyst a week.
   - **Here:** with the weekday adjustment the monitor raised 16 alarms in 9 months, about 0.4 a week. Of group 4's 8 flag days:
     - 2 traced to a single launch article;
     - 1 was a data problem;
     - the rest were calendar or launch-mix effects.
     
     That breakdown is what drove the monitor changes.
   - **For fixes:** fixed styles should end up with lower return rates than flagged styles still waiting for a fix, measured after their return window closes.
3. **What result would make me drop my own recommendation?**
   - **If return reasons showed the unexplained part of the September rise was a process change** (a returns-policy, courier or warehouse issue) rather than product, I'd drop "track new styles" as the lead action.
   - **If group 4 still flagged well above its expected count after launches were compared with like-for-like full-price stock,** then "the monitor misreads launch mix" is wrong and group 4 has a real problem.
   - **If i1001165's colour-1111 returns turned out to be mostly size-related,** it's a fit issue, not an image or quality one.

## Files

| File | What it is |
|---|---|
| `Returns_Monitor.xlsx` | **The front door.** `Today`, `Platform_Daily`, `Params`, `Flag_Counts` and `Monitor_Daily` columns E–U are live formulas over the daily data in `Monitor_Daily` A–D. `Weekly` and `DQ_Log` are static exports from SQL. Start at `Today`, then `Params`. |
| `sql/01_clean.sql` | Data-quality rules. Each rule logs how many rows it touched (`dq_log`). |
| `sql/02_monitor.sql` | Views: `v_daily`, `v_daily_monitor` (baseline + p-chart limit), `v_top_movers` (RANK + LAG), `v_weekly`. |
| `build.py` | Raw zip → SQLite → views → Excel. |
| `bridge_sep2015.py` | Reproduces the September memo's breakdown and mix figures from `returns.db` and checks each one against the memo. |
| `alarm_counts.py` | Reproduces the daily-alarm figures in this README and both memos from `returns.db`: the Excel flag rules recomputed in Python, the k table, and the weekday adjustment (factors, 18 → 16 alarms, 10 in September, a group-mix sensitivity). Checks each figure against the quoted value. The weekly review's figures (Monitoring cadence) are not covered. |
| `dashboard.html` | Interactive dashboard in one file, with no network requests. It embeds each group's daily units and returned units (the same series as `Monitor_Daily` A–D, no order lines) and recomputes the alarm rule in the browser. |
| `dashboard_build.py` | Writes the dashboard's data block from `returns.db`, after checking that its copy of the rule reproduces the `alarm_counts.py` figures. `--fixtures` also writes `checks/fixtures.json`. |
| `checks/dashboard_parity.js` | Compares the page's rule with the Python rule on 70 settings. Needs only Node. |
| `returns.db` | SQLite database built by the script. Not committed. |

## Rebuild
```powershell
python -I build.py data/raw/orders.zip
```
To reproduce the September memo's breakdown (takes about 45 seconds) and the daily-alarm figures (about 10 seconds):
```powershell
python -I bridge_sep2015.py
```
```powershell
python -I alarm_counts.py
```
To rebuild the dashboard's data and check the page against the Python rule:
```powershell
python -I dashboard_build.py --fixtures
```
```powershell
node checks/dashboard_parity.js
```
Open the workbook in Excel and it recalculates. **Rebuilding overwrites what was added by hand after the build:** the `Flags_Pivot` sheet, the `Month (yyyymm)` column in `Monitor_Daily`, and the entries in `Anomaly_Log` and `Action_Tracker`. Copy them out first. To get the raw data again:
```powershell
New-Item -ItemType Directory -Force data/raw; Invoke-WebRequest https://raw.githubusercontent.com/ISU-DMC/dmc2016/master/data/raw_data/orders.zip -OutFile data/raw/orders.zip
```
Query the database with any SQLite client (for example, DB Browser for SQLite). The SQL is standard and ports to PostgreSQL almost unchanged.

## Metric dictionary

| Metric | Definition | Why this way |
|---|---|---|
| Return % | returned units ÷ units ordered, by **order date** and product group | DMC has no return date, so every return is attributed to its order date. Every cohort here is fully mature, which a live system never is (see Limitations). |
| Baseline % | Pooled return % of the same group over the previous 56 calendar days, excluding today. Blank until a full 56-day window exists (from 2014-02-26) and the window holds ≥ 500 units. | 56 calendar days hold exactly 8 of each weekday, so the window's weekday mix doesn't drift as it slides. Pooling (total returns ÷ total units) weights days by units, not equally. Weekday effects are **not** removed (see Limitations). |
| Platform baseline % | The same calculation over all monitored groups combined | This is the JD's "platform nominal return %". Shown next to the group baseline, because some categories always run high. |
| Expected returns | units × baseline % | |
| **Excess returns** | returned units − expected returns | **The size of a spike in units, used for prioritising.** A big group with a small rise can outrank a small group that doubled. |
| p-chart upper limit | baseline + k × √(baseline × (1 − baseline) ÷ units) | One-sided, because only rises matter. The limit widens automatically on low-volume days. |
| σ_z (Laney-style) | Average \|change in z-score\| between consecutive sales days of the group ÷ 1.128, on calibration dates (up to 2014-12-31). Floored at 1. Set to 1 if fewer than 20 moving ranges. | Measures how much wider real day-to-day variation is than chance alone. "Laney-style" because z is measured against the rolling baseline, not against Laney's fixed centre line. |
| Laney-style upper limit | baseline + k × σ_z × √(baseline × (1 − baseline) ÷ units) | A p-chart limit widened by the measured overdispersion. It never narrows, because of the floor. |
| Flag | Return % above the upper limit **and** units ≥ minimum **and** excess ≥ minimum | A per-group, per-day screen (one-sided 3σ, no multiple-testing correction) plus materiality. |

All thresholds are blue input cells on `Params`, each with its reason. Three of them (minimum units 50, minimum excess 10, minimum moving ranges 20) are **assumptions** you should tune and defend.

## First-run facts (check them yourself)
- **Overdispersion:** σ_z is between 1.02 and 1.47 for every group that averages 50+ units a day. Group 3, the largest, is highest at 1.47.
- **Alarm volume:** after calibration there are 2,755 flaggable group-days. Pure binomial noise would raise about 4 alarms on those. The plain p-chart raises 51 and the Laney-style rule 18, which is about 0.07 a day, or roughly one every two weeks.
- **Weekday pattern:** 7 of the 18 Laney-style flags fall on Sundays. The two largest by excess returns are both group 3 on Sundays (2015-06-07 and 2015-05-17).
- **Monitorable groups:** four groups (15, 43, 45, 50) average fewer than 50 units a day, so they cannot be monitored daily.
- **Borderline flags:** group 1 on 2015-09-02 is 66.67% against a 66.71% limit, so small changes to σ_z flip it.

## Data-quality rules (from `DQ_Log`)
- Excluded:
  - quantity = 0 (31,643 rows);
  - returns > quantity (1 more row);
  - missing product group (351 rows).
  - Result: 2,325,165 rows in, 2,293,170 clean.
- Counted only, with no flag column:
  - price = 0 on 15,200 kept lines. The other 31,643 zero-price lines are the quantity-0 lines already excluded. The data dictionary says price should be positive, so these are worth a question.
  - 0 duplicate lines among kept rows. The single raw duplicate had no product group.
- Groups with fewer than 1,000 units in total (32 rows) are left out of the daily monitor.

## Limitations (say these before an interviewer does)
- **Different market:** European retailer, 2014-15, about 52% return rate. Use relative effects, not levels.
- **Missing dimensions:** no brand, no return reason, no pincode, no warehouse.
- **No return lag:** this data cannot show it. In a live system, yesterday's orders have barely started coming back, so recent days look healthy unless each cohort is compared with the baseline *at the same age*. Tier B adds a labelled synthetic module for this.
- **Weekday effect not removed in the workbook:** platform return % runs about 1.8 pp higher on Sundays than on Thursdays, and the workbook's flags ignore it. `alarm_counts.py` applies the weekday adjustment (18 → 16 alarms); building it into the workbook is a Tier B item.
- **Baseline contamination:** the baseline still includes earlier flagged days, so a long spike slightly inflates its own baseline. Excluding flagged days is a Tier B item.
- **σ_z for small groups:** it is estimated mostly from low-volume days where z is coarse. Those groups can't be flagged daily anyway.
- **Partial weeks:** the first and last weeks in `Weekly` are incomplete. Leave them out of week-on-week comparisons.

**If asked "which payment code is COD?"** The official data dictionary does not decode `paymentMethod`. Some codes look like German abbreviations, but I haven't confirmed that, so I treat them as anonymous cohorts. BPRG is 78% of lines and has the highest return rate. At Myntra, COD vs prepaid is one of the first cuts I would make, right after return reason.

## Your work (left to you on purpose: you will be asked to explain it live)
- [x] **1. Mix vs rate.** In `Weekly`, take the 2-3 biggest week-on-week platform moves and split each into a mix effect `SUMPRODUCT(Δshare, old rate)` and a rate effect `SUMPRODUCT(new share, Δrate)`. Re-check with the other week's weights. *Done month-on-month for Aug → Sep 2015 (by group, new vs carry-over styles, zero-price items, cohort, payment, vouchers), with both base months checked. The week-on-week version was not done.*
- [x] **2. Read `Params` → "Rise caught ~80%".** *Done: see [Monitoring cadence](#monitoring-cadence-task-2).* Which groups can be monitored daily, and which need weekly or article-level monitoring?
- [x] **3. Weekday check.** Does each big flag survive against the *same weekday's* baseline (for example, the previous 8 Sundays)? Start with the two group-3 Sunday flags. *The weekday-factor version that the memos use is reproduced by `alarm_counts.py`.*
- [x] **4. One worked root-cause analysis** on the largest flag that survives step 3: group → article → size → payment code → new vs repeat customer. Log it in `Anomaly_Log`, then write a 1-page evidence page with the interim fix and the structural fix. *Reframed: the September flags turned out to be one platform-wide event, so the analysis was done at platform level (see the [memo](memo_sep2015_returns.md)). The article and size drill-down was then done for group 4, the most-flagged group: [evidence_group4.md](evidence_group4.md). Entries are logged in `Anomaly_Log` and `Action_Tracker`.*
- [x] **5. Pivot.** Build a pivot of flags by group and month yourself (a must-show Excel skill). *Done: the `Flags_Pivot` sheet counts the built-in Laney flags by order month (rows) and group (columns), 24 flags in total (18 in 2015). It was added in Excel after the build, so **running `build.py` again removes it**. To recreate it (about 2 minutes):*
  1. Click any cell in `Monitor_Daily`, then Insert → PivotTable → New worksheet.
  2. **Filters:** `Flag: Laney` = TRUE.
  3. **Rows:** `Date`. Excel groups it into years and months automatically; remove "Quarters" if it appears.
  4. **Columns:** `Group`.
  5. **Values:** `Units`, then Value Field Settings → **Count**. This gives the number of flagged group-days.
- [x] **6. Threshold memo (1 page).** Why k = 3, alarm volume against team capacity (`Flag_Counts`), and what a category manager does with a flag. *Done: [memo_thresholds.md](memo_thresholds.md).*
- [x] **7. SQL practice.** *Done: a practice set is in [sql/practice.md](sql/practice.md), with these two queries plus four common interview patterns. Solutions are hidden, and all of them are checked against the data. Writing them from memory is still on you.* Rewrite `v_top_movers` from memory, then write a new-vs-repeat customer query (`MIN(order_date) OVER (PARTITION BY customer_id)`). Treat Jan-Jun 2014 as history only, because everyone looks "new" at the start of the data.

## Tier B (after the MVP)
1. Inject labelled spikes (on the logit scale) into the real daily series. Score naive +X pp vs p-chart vs Laney-style on detection delay against alarms per day.
2. Regression-to-the-mean placebo: measure how much flagged article-weeks fall with no intervention at all.
3. A synthetic return-lag module, clearly labelled.
4. Exclude flagged days from the baseline; add a weekday-matched baseline.
5. Bracketing (the same article ordered in 2+ sizes) and a serial-returner Pareto curve.
6. 2-3 evidence packs and the action tracker.

## Sources
- p-chart: [NIST e-Handbook 6.3.3.2](https://www.itl.nist.gov/div898/handbook/pmc/section3/pmc332.htm)
- Laney p′: described in Minitab's documentation. Find and read Laney's original paper before citing it.
- Regression to the mean: [Barnett et al. 2005](https://academic.oup.com/ije/article/34/1/215/638499)

## Licence
Code and documents in this repository are under the MIT licence ([LICENSE](LICENSE)). It does not cover the Data Mining Cup 2016 order data, which is not redistributed here: the raw zip and `returns.db` are git-ignored, and `Returns_Monitor.xlsx` and `dashboard.html` hold only aggregates derived from it (totals per product group by day or week), not order lines.
