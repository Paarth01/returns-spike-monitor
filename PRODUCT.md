# Product

<!-- impeccable:product-schema 1 -->

## Platform

web

## Stack

One self-contained `dashboard.html`: vanilla JavaScript and inline SVG, no framework, no build step, no network requests or web fonts. A Python script writes only the JSON data block inside the page, from `returns.db` (built by `build.py`, git-ignored) and the figures the committed scripts reproduce; a parity test checks the page's alarm and cluster rules against the Python copy in `dashboard_build.py`, which first reproduces 49 figures quoted in the README and memos (48 of them also checked by `alarm_counts.py`). Confirmed by the user on 2026-12-31 (React + Vite was offered and declined). Same stack as the author's `campaign-incrementality` and `cod-rto-policy` dashboards; the visual world is deliberately its own (confirmed the same day).

## Users

- **Primary (confirmed):** hiring managers and recruiters for business-analyst internships, especially Myntra's Customer Experience team (Returns and Post-Purchase charters), opening the dashboard from the GitHub README or a CV link and skimming it for one to three minutes on a laptop or a phone. Their job: judge whether the author can build a daily return monitor that does not cry wolf, and turn its alarms into causes and owners.
- **Secondary:** a returns or category analyst who wants to see how the alarm volume and what gets caught change with the sensitivity (k), the noise correction, the weekday adjustment and the materiality minimums. The page illustrates the method on public data; it does not hold their data.

## Product Purpose

Answer "What daily rule catches a real return spike early without flooding category managers, and once it fires, how do we trace it to a cause and an owner?" on real order lines from a European online fashion retailer (Data Mining Cup 2016, Jan 2014 – Sep 2015, about 52% of units returned). Success: within a minute the visitor sees the rule (k = 3 with a measured noise correction: 16 alarms in Jan–Sep 2015 with the weekday adjustment, against 51 for a plain 3-sigma rule), the September finding (10 alarms were one platform-wide rise of +2.59 pp), and how the alarm count moves when they change the dial; on a closer look, every figure traces to `alarm_counts.py`, `bridge_sep2015.py`, the workbook or the memos.

## Positioning

A noise-aware alarm (Laney-style widening measured per group) with materiality minimums and a weekday adjustment, judged by alarm volume against analyst capacity, not by sensitivity alone; alarms are then traced to one platform event rather than ten separate problems, with a playbook of owners and closure codes. A typical returns dashboard plots return % and colours anything above average red; this one shows why most red days are noise, calendar or mix, and which ones need a person.

## Operating Context

- Reached from the GitHub README or a CV; intended for GitHub Pages; also opened as a local file with no server or internet.
- Read alongside `README.md`, `memo_thresholds.md`, `memo_sep2015_returns.md`, `evidence_group4.md` and `Returns_Monitor.xlsx` (the Excel front door).

## Capabilities and Constraints

- The page recomputes the daily alarm rule exactly as `alarm_counts.py` does (56-day pooled baseline with at least 500 units and a full warm-up window; limit = baseline + k × σ_z × √(baseline(1 − baseline)/units); flag = return % above the limit, at least 50 units and at least 10 excess returns; σ_z calibrated on dates up to 2014-12-31; alarms counted Jan–Sep 2015; weekday factors from 2014) and must not invent data.
- The defaults (k = 3, σ_z on, weekday adjustment on, minimums 50 units and 10 excess returns) give the figures the memos quote (16 alarms, 10 in September); any other setting is an illustration and must be labelled so. The workbook's own flags are the unadjusted rule (18 alarms).
- Figures not reproduced by a committed script must be labelled with their source: the weekly review's "week-long rise caught" column (README, Monitoring cadence) and the group 4 evidence pack (scratch scripts, not committed).
- Terminology: return % = returned units ÷ units ordered, by order date; "alarm" or "flag", never "spike", for a flagged group-day (some alarms are marginal); product group stands in for Myntra's BT.
- Never call this Myntra data; never call any `paymentMethod` code COD (the codes are undocumented); state the dataset and dates.

## Evidence on Hand

- `returns.db` (git-ignored; rebuilt by `build.py` from the public DMC 2016 zip), `Returns_Monitor.xlsx`, `alarm_counts.py` (59 daily-alarm checks), `bridge_sep2015.py` (September breakdown and mix figures), `README.md`, the two memos, `evidence_group4.md`, `sql/`.
- Absent, and not to be fabricated: brand, return reason, return date (so no return lag), pincode, warehouse, Myntra data, any data after Sep 2015, measured costs per return, real owner names.

## Product Principles

1. Decision first, evidence one step away: the rule, its alarm volume and the September finding lead; method and caveats are always reachable.
2. Never overstate: keep "reproduced by a script", "from the memo or README" and "illustration at your settings" visibly distinct.
3. Interactive means the visitor can test the rule: every control changes a real computation over the real daily data.
4. Traceable: every figure maps to a committed script, the workbook or a memo, and the page says which.
5. Works anywhere: offline, on a phone, by keyboard, with a screen reader, and on paper.

## Accessibility & Inclusion

WCAG 2.2 AA: keyboard operation of every control and chart, visible focus, sufficient text and non-text contrast in light and dark themes, no colour-only encoding, reflow to 320 px, reduced-motion support, and every chart's values available as text.
