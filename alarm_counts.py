"""Reproduce the daily-alarm figures in README.md and the memos, including the weekday adjustment, from returns.db.

Usage:  python -I alarm_counts.py        (returns.db is built by build.py; takes about 10 seconds)
Not covered: the weekly review's figures (README "Monitoring cadence").

1. Recomputes the Excel monitor's daily flags in Python, with the same rules and defaults as
   Monitor_Daily and Params: 56-day pooled baseline (>= 500 units), one-sided limit
   baseline + k x sigma_z x SE, flag = return % above the limit, >= 50 units and >= 10 excess returns.
   sigma_z = mean |change in z| between a group's consecutive sales days / 1.128 on dates up to
   2014-12-31, floored at 1 (1 if fewer than 20 moving ranges). Alarms are counted Jan-Sep 2015.
2. Weekday adjustment: baseline' = baseline x factor(weekday of the day judged), where
   factor = 2014 pooled return % on that weekday / 2014 pooled return %, all monitored groups.
   sigma_z stays as calibrated on the unadjusted baseline. In a live monitor, re-estimate the
   factors each year on the previous year. Sensitivity: a group-mix-standardised factor
   (observed / expected at each group's 2014 rate) is also computed and its alarm count checked.
Each figure is compared with the value quoted in README.md, memo_thresholds.md or memo_sep2015_returns.md.
"""
import sqlite3
from collections import defaultdict
from datetime import date, timedelta
from math import erf, sqrt
from pathlib import Path

DB = Path(__file__).resolve().parent / "returns.db"
con = sqlite3.connect(DB.as_uri() + "?mode=ro", uri=True)  # as_uri escapes #, ? and % in folder names

K, MIN_UNITS, MIN_EXCESS, MIN_MR, CAL_END = 3, 50, 10, 20, "2014-12-31"  # Params defaults
DAY = ["Mon", "Tue", "Wed", "Thu", "Fri", "Sat", "Sun"]
wd = lambda d: date.fromisoformat(d).weekday()  # noqa: E731

# One row per group x sales day, sorted like Monitor_Daily; baseline_rate is Monitor_Daily column H.
rows = con.execute("SELECT product_group, order_date, units, returned_units, baseline_rate "
                   "FROM v_daily_monitor ORDER BY product_group, order_date").fetchall()

# ---------- sigma_z per group (Params column E) ----------
mr = defaultdict(list)
prev_g = prev_z = None
for g, d, u, ret, h in rows:
    se = sqrt(h * (1 - h) / u) if h is not None else None
    z = (ret / u - h) / se if se else None
    if g == prev_g and z is not None and prev_z is not None and d <= CAL_END:
        mr[g].append(abs(z - prev_z))
    prev_g, prev_z = g, z
groups = sorted({r[0] for r in rows})
sigma = {g: 1.0 if len(mr[g]) < max(1, MIN_MR) else max(1.0, sum(mr[g]) / len(mr[g]) / 1.128) for g in groups}


def flags(k, use_sigma=True, factor=None, all_dates=False):
    """{(group, date): (return %, adjusted baseline, limit)} for evaluation dates (after calibration)."""
    out = {}
    for g, d, u, ret, h in rows:
        if (d <= CAL_END and not all_dates) or h is None:
            continue
        h = h * factor[wd(d)] if factor else h
        ucl = h + k * (sigma[g] if use_sigma else 1) * sqrt(h * (1 - h) / u)
        if ret / u > ucl and u >= MIN_UNITS and round(ret - u * h, 2) >= MIN_EXCESS:
            out[(g, d)] = (ret / u, h, ucl)
    return out


def noise(k):  # alarms expected from pure binomial noise: flaggable days x P(Z > k)
    return flaggable * (1 - 0.5 * (1 + erf(k / sqrt(2))))


sep = lambda f: [key for key in f if key[1].startswith("2015-09")]  # noqa: E731
flaggable = sum(1 for g, d, u, _, h in rows if d > CAL_END and h is not None and u >= MIN_UNITS)

# ---------- 1. the unadjusted monitor ----------
laney, pchart = flags(K), flags(K, use_sigma=False)
by_k = {k: flags(k) for k in (2, 2.5, 3, 3.5, 4)}
units, days = defaultdict(int), defaultdict(int)
returned = defaultdict(int)
for g, d, u, ret, _ in rows:
    units[g] += u
    days[g] += 1
    returned[g] += ret
avg = {g: units[g] / days[g] for g in groups}
busy = [g for g in groups if avg[g] >= MIN_UNITS]
big = max(groups, key=lambda g: units[g])
p_big = returned[big] / units[big]
caught = {k: (k + 0.84) * sigma[big] * sqrt(p_big * (1 - p_big) / avg[big]) * 100 for k in by_k}
excess = {(g, d): ret - u * h for g, d, u, ret, h in rows if h is not None}
top2 = sorted(laney, key=excess.get, reverse=True)[:2]
u1, r1, h1 = next((u, ret, h) for g, d, u, ret, h in rows if (g, d) == (1, "2015-09-02"))
g1_rate, g1_limit = r1 / u1, h1 + K * sigma[1] * sqrt(h1 * (1 - h1) / u1)  # README: a borderline non-flag

# ---------- 2. the weekday adjustment ----------
tot = defaultdict(lambda: [0, 0])
for g, d, u, ret, _ in rows:
    if d.startswith("2014"):
        tot[wd(d)][0] += u
        tot[wd(d)][1] += ret
overall = sum(r for _, r in tot.values()) / sum(u for u, _ in tot.values())
factor = {w: tot[w][1] / tot[w][0] / overall for w in range(7)}
adjusted = flags(K, factor=factor)
removed, added = sorted(laney.keys() - adjusted.keys()), sorted(adjusted.keys() - laney.keys())
sundays = lambda f: [key for key in f if wd(key[1]) == 6]  # noqa: E731
margins = sorted((r - ucl) * 100 for key, (r, _, ucl) in adjusted.items() if key[1].startswith("2015-09"))
new_margins = sorted(round((adjusted[key][0] - adjusted[key][2]) * 100, 2) for key in added)
weeks = sum(1 for d in {r[1] for r in rows} if d > CAL_END) / 7  # 273 evaluation dates
every = flags(K, all_dates=True)  # Flags_Pivot counts the built-in flags over all dates
g4_days = {d for g, d in every if g == 4} | {d for g, d in adjusted if g == 4}

# Sensitivity: mix-standardised weekday factor (removes group mix from the platform factor).
rate14 = defaultdict(lambda: [0, 0])
for g, d, u, ret, _ in rows:
    if d.startswith("2014"):
        rate14[g][0] += u
        rate14[g][1] += ret
obs, exp_ = defaultdict(float), defaultdict(float)
for g, d, u, ret, _ in rows:
    if d.startswith("2014"):
        obs[wd(d)] += ret
        exp_[wd(d)] += u * rate14[g][1] / rate14[g][0]
std_factor = {w: obs[w] / exp_[w] for w in range(7)}
std_adjusted = flags(K, factor=std_factor)

# Same-weekday baseline (task 3): the same group's previous 8 same weekdays, pooled.
by_gd = {(g, d): (u, ret) for g, d, u, ret, _ in rows}
def same_weekday_limit(g, d):
    past = [by_gd.get((g, (date.fromisoformat(d) - timedelta(days=7 * n)).isoformat())) for n in range(1, 9)]
    bu, br = sum(x[0] for x in past if x), sum(x[1] for x in past if x)
    h = br / bu
    return h + K * sigma[g] * sqrt(h * (1 - h) / by_gd[(g, d)][0])
g5_rate = by_gd[(5, "2015-09-20")][1] / by_gd[(5, "2015-09-20")][0]
g5_limit = same_weekday_limit(5, "2015-09-20")

# ---------- report ----------
print("Weekday factors (2014, all monitored groups): "
      + ", ".join(f"{DAY[w]} {factor[w]:.3f}" for w in range(7)))
print("\nAlarms after the weekday adjustment (Jan-Sep 2015):")
print("  group  date        day  return %  adj. baseline  limit    over by (pp)")
for g, d in sorted(adjusted, key=lambda key: key[1]):
    r, h, ucl = adjusted[(g, d)]
    tag = "  (new)" if (g, d) in added else ""
    print(f"  {g:>5}  {d}  {DAY[wd(d)]}  {r:7.2%}   {h:7.2%}       {ucl:7.2%}  {(r - ucl) * 100:5.2f}{tag}")
print("Removed by the adjustment: " + ", ".join(f"g{g} {d} {DAY[wd(d)]}" for g, d in removed))
print()

CHECKS = [  # (label, computed, value quoted in README / memos, decimals)
    ("Flaggable group-days (README)", flaggable, 2755, 0),
    ("Alarms, plain p-chart k=3 (README)", len(pchart), 51, 0),
    ("Alarms, Laney-style k=3 (README)", len(laney), 18, 0),
    ("Expected from binomial noise, k=3 (interview_answers)", noise(3), 3.7, 1),
    ("Alarms per day, k=3 (README)", len(laney) / (weeks * 7), 0.07, 2),
    ("Built-in Laney flags, all dates (Flags_Pivot)", len(every), 24, 0),
    ("Sunday alarms before adjustment (README)", len(sundays(laney)), 7, 0),
    ("Lowest sigma_z, groups with 50+ units/day", min(sigma[g] for g in busy), 1.02, 2),
    ("Highest sigma_z (group 3)", sigma[3], 1.47, 2),
    ("Group with the highest sigma_z among them", max(busy, key=sigma.get), 3, 0),
    ("Groups averaging under 50 units/day", len(groups) - len(busy), 4, 0),
    ("Two largest alarms: group 3, Sun 2015-06-07 & 05-17", sorted(top2) == [(3, "2015-05-17"), (3, "2015-06-07")], 1, 0),
    ("Group 1, 2015-09-02 return % (README)", g1_rate * 100, 66.67, 2),
    ("Group 1, 2015-09-02 Laney limit % (README)", g1_limit * 100, 66.71, 2),
    *[(f"Alarms Jan-Sep 2015, k={k} (thresholds memo)", len(by_k[k]), n, 0)
      for k, n in zip(by_k, [112, 54, 18, 5, 2])],
    *[(f"Alarms in Sep 2015, k={k} (thresholds memo)", len(sep(by_k[k])), n, 0)
      for k, n in zip(by_k, [47, 28, 7, 4, 2])],
    *[(f"Expected from noise, k={k} (thresholds memo)", noise(k), n, 0) for k, n in zip(by_k, [63, 17, 4, 1, 0])],
    *[(f"Alarms per week, k={k} (thresholds memo)", len(by_k[k]) / weeks, n, dp)
      for k, n, dp in zip(by_k, [2.9, 1.4, 0.5, 0.1, 0.05], [1, 1, 1, 1, 2])],
    *[(f"Largest group, one-day jump caught, k={k}, pp", caught[k], n, 1)
      for k, n in zip(by_k, [5.5, 6.5, 7.5, 8.5, 9.4])],
    ("k=3.5 alarms Jan-Aug 2015 (thresholds memo)", len(by_k[3.5]) - len(sep(by_k[3.5])), 1, 0),
    ("Sunday factor", factor[6], 1.024, 3),
    ("Thursday factor", factor[3], 0.993, 3),
    ("Alarms after weekday adjustment", len(adjusted), 16, 0),
    ("Sunday alarms removed", len(removed), 5, 0),
    ("All removed alarms are Sundays", all(wd(d) == 6 for _, d in removed), 1, 0),
    ("New weekday alarms", len(added), 3, 0),
    ("New alarms fall on Wed, Thu, Fri", sorted(wd(d) for _, d in added) == [2, 3, 4], 1, 0),
    ("New alarms clear the limit by 0.06, 0.15, 0.34 pp (README)", new_margins == [0.06, 0.15, 0.34], 1, 0),
    ("Alarms per week after adjustment (README)", len(adjusted) / weeks, 0.4, 1),
    ("Group 4 flag days, all dates (README, evidence pack)", len(g4_days), 8, 0),
    ("September alarms after adjustment (Sep memo)", len(sep(adjusted)), 10, 0),
    ("Groups with a September alarm", len({g for g, _ in sep(adjusted)}), 6, 0),
    ("September alarms clearing the limit by < 0.35 pp", sum(m < 0.35 for m in margins), 3, 0),
    ("Group 5, Sun 2015-09-20 return %", g5_rate * 100, 67.81, 2),
    ("  its same-weekday limit % (above it: no alarm, Sep memo)", g5_limit * 100, 68.10, 2),
    ("Mix-standardised Sunday factor (Sep memo)", std_factor[6], 1.030, 3),
    ("Mix-standardised Thursday factor (Sep memo)", std_factor[3], 0.991, 3),
    ("Alarms with the mix-standardised factor (Sep memo)", len(std_adjusted), 17, 0),
    ("  of which in September (Sep memo)", len(sep(std_adjusted)), 11, 0),
]
bad = 0
for label, got, quoted, dp in CHECKS:
    ok = round(float(got), dp) == round(quoted, dp)
    bad += not ok
    print(f"{'OK ' if ok else 'XX '} {label:52s} {float(got):9.3f}   quoted: {quoted}")
print("All alarm figures reproduced." if not bad else f"{bad} figure(s) differ from the README or memos.")
