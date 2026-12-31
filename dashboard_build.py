"""Writes the data block of dashboard.html from returns.db, and the parity fixtures.

Usage:  python -I dashboard_build.py              (after build.py; returns.db is git-ignored)
        python -I dashboard_build.py --fixtures   (also rewrites checks/fixtures.json for checks/dashboard_parity.js)

The parity test needs only dashboard.html and the committed checks/fixtures.json:  node checks/dashboard_parity.js

dashboard.html is both the template and the output: only the JSON inside its <script id="data"> tag changes.
The page recomputes the daily alarm rule in the browser exactly as alarm_counts.py does. This script
re-implements that rule with every setting exposed (k, the noise correction, the weekday adjustment, the
minimums) and the memo's cluster rule, and first checks, at the defaults, the alarm_counts.py figures the page
shows (EXPECT below; the page's self-check recomputes the same list).
"""
import json
import random
import re
import sqlite3
import sys
from collections import defaultdict
from datetime import date, timedelta
from math import erf, sqrt
from pathlib import Path

HERE = Path(__file__).resolve().parent
DB = HERE / "returns.db"
if not DB.exists():
    sys.exit("returns.db is missing: run python -I build.py data/raw/orders.zip first")
con = sqlite3.connect(DB.as_uri() + "?mode=ro", uri=True)  # as_uri escapes #, ? and % in folder names

CAL_END, MIN_MR, WINDOW, MIN_BASE_UNITS = "2014-12-31", 20, 56, 500
DEFAULTS = {"k": 3.0, "sigma": True, "weekday": "platform", "minUnits": 50, "minExcess": 10}
wd = lambda d: date.fromisoformat(d).weekday()  # noqa: E731  Mon = 0

# The daily series per group (v_daily keeps groups with >= 1,000 units), and the baseline v_daily_monitor computes.
rows = con.execute("SELECT product_group, order_date, units, returned_units, baseline_rate "
                   "FROM v_daily_monitor ORDER BY product_group, order_date").fetchall()
groups = sorted({r[0] for r in rows})
D0 = date.fromisoformat(min(r[1] for r in rows))
idx = lambda d: (date.fromisoformat(d) - D0).days  # noqa: E731


def baselines():
    """Recompute v_daily_monitor's baseline from the series, to prove the page can (56 calendar days, >= 500 units)."""
    by_g = defaultdict(list)
    for g, d, u, r, _ in rows:
        by_g[g].append((idx(d), u, r))
    out = {}
    for g, s in by_g.items():
        for i, (di, u, r) in enumerate(s):
            bu = sum(x[1] for x in s if di - WINDOW <= x[0] <= di - 1)
            br = sum(x[2] for x in s if di - WINDOW <= x[0] <= di - 1)
            out[(g, di)] = br / bu if bu >= MIN_BASE_UNITS and di >= WINDOW else None
    return out


base = baselines()
for g, d, u, r, h in rows:  # the page's baseline must equal SQLite's exactly
    b = base[(g, idx(d))]
    if (b is None) != (h is None) or (b is not None and abs(b - h) > 1e-12):
        sys.exit(f"baseline mismatch for group {g} on {d}: {b} vs {h}")


def sigma_z(min_mr=MIN_MR):
    mr, prev_g, prev_z = defaultdict(list), None, None
    for g, d, u, ret, h in rows:
        se = sqrt(h * (1 - h) / u) if h is not None else None
        z = (ret / u - h) / se if se else None
        if g == prev_g and z is not None and prev_z is not None and d <= CAL_END:
            mr[g].append(abs(z - prev_z))
        prev_g, prev_z = g, z
    return {g: 1.0 if len(mr[g]) < max(1, min_mr) else max(1.0, sum(mr[g]) / len(mr[g]) / 1.128) for g in groups}


SIGMA = sigma_z()


def weekday_factors():
    tot, rate14 = defaultdict(lambda: [0, 0]), defaultdict(lambda: [0, 0])
    for g, d, u, ret, _ in rows:
        if d.startswith("2014"):
            tot[wd(d)][0] += u
            tot[wd(d)][1] += ret
            rate14[g][0] += u
            rate14[g][1] += ret
    overall = sum(r for _, r in tot.values()) / sum(u for u, _ in tot.values())
    platform = {w: tot[w][1] / tot[w][0] / overall for w in range(7)}
    obs, exp_ = defaultdict(float), defaultdict(float)
    for g, d, u, ret, _ in rows:
        if d.startswith("2014"):
            obs[wd(d)] += ret
            exp_[wd(d)] += u * rate14[g][1] / rate14[g][0]
    mix = {w: obs[w] / exp_[w] for w in range(7)}
    return platform, mix


FACTORS = dict(zip(("platform", "mix"), weekday_factors()))


def clusters(alarms, min_groups=3, days=7):
    """The memo's rule, as the page applies it: an alarm opens a platform review when 3+ groups flag within the
    trailing 7 days; later alarms within 7 days of the review's last alarm join it. [(start, opens, end, n, groups)]"""
    a, out, cur = sorted(((idx(d), g) for g, d in alarms)), [], None
    for i, (di, g) in enumerate(a):
        if cur and di - cur["last"] <= days - 1:
            cur["n"] += 1
            cur["groups"].add(g)
            cur["last"] = di
            continue
        if cur:
            out.append(cur)
            cur = None
        win = [x for x in a[:i + 1] if x[0] > di - days]
        if len({x[1] for x in win}) >= min_groups:
            cur = {"start": min(x[0] for x in win), "opens": di, "last": di, "n": len(win), "groups": {x[1] for x in win}}
    if cur:
        out.append(cur)
    return [(c["start"], c["opens"], c["last"], c["n"], sorted(c["groups"])) for c in out]


def flags(k=3.0, sigma=True, weekday="platform", minUnits=50, minExcess=10, all_dates=False):
    """{(group, date): (return %, adjusted baseline, limit)}: alarm_counts.flags with every setting exposed."""
    f = FACTORS.get(weekday)
    out = {}
    for g, d, u, ret, h in rows:
        if (d <= CAL_END and not all_dates) or h is None:
            continue
        h = h * f[wd(d)] if f else h
        ucl = h + k * (SIGMA[g] if sigma else 1) * sqrt(h * (1 - h) / u)
        if ret / u > ucl and u >= minUnits and round(ret - u * h, 2) >= minExcess:
            out[(g, d)] = (ret / u, h, ucl)
    return out


# ---------- check the defaults against the alarm_counts.py figures the page shows ----------
eval_dates = sorted({d for _, d, *_ in rows if d > CAL_END})
weeks = len(eval_dates) / 7
eligible = lambda m: sum(1 for g, d, u, _, h in rows if d > CAL_END and h is not None and u >= m)  # noqa: E731
flaggable = eligible(50)
noise = lambda k, m=50: eligible(m) * (1 - 0.5 * (1 + erf(k / sqrt(2))))  # noqa: E731
sep = lambda f: [key for key in f if key[1].startswith("2015-09")]  # noqa: E731
unadj = dict(DEFAULTS, weekday="none")
laney, pchart, adjusted = flags(**unadj), flags(**dict(unadj, sigma=False)), flags(**DEFAULTS)
by_k = {k: flags(**dict(unadj, k=k)) for k in (2, 2.5, 3, 3.5, 4)}
mixed = flags(**dict(DEFAULTS, weekday="mix"))
every = flags(**unadj, all_dates=True)
g4 = {d for g, d in every if g == 4} | {d for g, d in adjusted if g == 4}
units, days, returned = defaultdict(int), defaultdict(int), defaultdict(int)
for g, d, u, ret, _ in rows:
    units[g] += u
    days[g] += 1
    returned[g] += ret
big = max(groups, key=lambda g: units[g])
busy = [g for g in groups if units[g] / days[g] >= 50]
caught = lambda k, g, sig=True: (k + 0.84) * (SIGMA[g] if sig else 1) * sqrt(returned[g] / units[g] * (1 - returned[g] / units[g]) / (units[g] / days[g])) * 100  # noqa: E731
sundays = lambda f: [key for key in f if wd(key[1]) == 6]  # noqa: E731
cl = clusters(adjusted)
KS = ("2", "2.5", "3", "3.5", "4")
# One table: (key in the page's expect block, label, computed, value quoted in the README / memos, decimals).
EXPECT = [("flaggable", "Group-days that could flag (README)", flaggable, 2755, 0),
          ("pchart", "Alarms, plain p-chart k=3 (README)", len(pchart), 51, 0),
          ("laney", "Alarms, noise-corrected k=3 (workbook)", len(laney), 18, 0),
          ("adjusted", "Alarms with the weekday adjustment", len(adjusted), 16, 0),
          ("perWeekAdjusted", "Alarms per week with the adjustment (README)", len(adjusted) / weeks, 0.4, 1),
          ("sepAdjusted", "  of which in September (Sep memo)", len(sep(adjusted)), 10, 0),
          ("sepGroups", "  groups with a September alarm", len({g for g, _ in sep(adjusted)}), 6, 0),
          ("sundaysBefore", "Sunday alarms before the adjustment (README)", len(sundays(laney)), 7, 0),
          ("removed", "  removed by the adjustment", len(set(laney) - set(adjusted)), 5, 0),
          ("added", "  new weekday alarms", len(set(adjusted) - set(laney)), 3, 0),
          ("mixed", "Alarms, group-mix weekday factor (Sep memo)", len(mixed), 17, 0),
          ("sepMixed", "  of which in September", len(sep(mixed)), 11, 0),
          ("every", "Built-in flags over all dates (Flags_Pivot)", len(every), 24, 0),
          ("g4days", "Group 4 flag days (evidence pack)", len(g4), 8, 0),
          ("reviewOpens", "One platform review, opening 2 Sep 2015 (thresholds memo)", cl[0][1] if len(cl) == 1 else -1, idx("2015-09-02"), 0),
          *[(f"byK.{k}", f"Alarms at k {k} (thresholds memo)", len(by_k[float(k)]), n, 0) for k, n in zip(KS, [112, 54, 18, 5, 2])],
          *[(f"sepByK.{k}", f"  in September, k {k}", len(sep(by_k[float(k)])), n, 0) for k, n in zip(KS, [47, 28, 7, 4, 2])],
          *[(f"perWeek.{k}", f"  per week, k {k}", len(by_k[float(k)]) / weeks, n, dp) for k, n, dp in zip(KS, [2.9, 1.4, 0.5, 0.1, 0.05], [1, 1, 1, 1, 2])],
          *[(f"noise.{k}", f"  expected from chance, k {k}", noise(float(k)), n, 0) for k, n in zip(KS, [63, 17, 4, 1, 0])],
          ("noise3", "Expected from chance at k 3 (interview answers)", noise(3), 3.7, 1),
          ("sunday", "Sunday factor", FACTORS["platform"][6], 1.024, 3), ("thursday", "Thursday factor", FACTORS["platform"][3], 0.993, 3),
          ("mixSunday", "Group-mix Sunday factor", FACTORS["mix"][6], 1.030, 3), ("mixThursday", "Group-mix Thursday factor", FACTORS["mix"][3], 0.991, 3),
          ("sigma3", "σ_z of group 3", SIGMA[3], 1.47, 2), ("sigmaTop", "Group with the highest σ_z (50+ units a day)", max(busy, key=SIGMA.get), 3, 0),
          ("sigmaLow", "Lowest σ_z, groups with 50+ units a day", min(SIGMA[g] for g in busy), 1.02, 2),
          ("small", "Groups averaging under 50 units a day", len(groups) - len(busy), 4, 0),
          *[(f"caught.{k}", f"Largest group, one-day jump caught at k {k} (pp)", caught(float(k), big), v, 1) for k, v in zip(KS, [5.5, 6.5, 7.5, 8.5, 9.4])]]
bad = [(label, got, want) for _, label, got, want, dp in EXPECT if round(float(got), dp) != round(want, dp)]
if bad:
    sys.exit(f"the re-implemented rule does not reproduce alarm_counts.py: {bad}")
expect = {}
for key, label, _, want, dp in EXPECT:
    *path, last = key.split(".", 1)  # "byK.2.5" -> byK, 2.5
    node = expect
    for part in path:
        node = node.setdefault(part, {})
    node[last] = {"label": label, "value": want, "dp": dp}


series = []
for g in groups:
    s = [(idx(d), u, ret) for gg, d, u, ret, _ in rows if gg == g]
    series.append({"g": g, "d": [x[0] for x in s], "u": [x[1] for x in s], "r": [x[2] for x in s]})
dq = [{"rule": rule, "action": action, "rows": n} for rule, action, n in con.execute("SELECT * FROM dq_log").fetchall()]
data = {
    "meta": {"start": D0.isoformat(), "calEnd": CAL_END, "evalStart": eval_dates[0], "evalEnd": eval_dates[-1],
             "window": WINDOW, "minBaseUnits": MIN_BASE_UNITS, "minMR": MIN_MR},
    "defaults": DEFAULTS, "series": series, "dq": dq,
    # Values quoted in the README and memos, which the page recomputes at the defaults (its self-check).
    "expect": expect,
}
page = HERE / "dashboard.html"
html = page.read_text(encoding="utf-8")
block = json.dumps(data, ensure_ascii=False, separators=(",", ":"), allow_nan=False).replace("</", "<\\/")
html, n = re.subn(r'(<script id="data" type="application/json">).*?(</script>)', lambda m: m.group(1) + block + m.group(2), html, flags=re.S)
if n != 1:
    sys.exit("data block not found in dashboard.html")
page.write_text(html, encoding="utf-8", newline="\n")
print(f"wrote the data block of dashboard.html ({len(block):,} characters); the defaults reproduce all {len(EXPECT)} quoted figures")

if "--fixtures" in sys.argv:
    rng = random.Random(20261231)
    cases = [dict(DEFAULTS), unadj, dict(unadj, sigma=False), dict(DEFAULTS, weekday="mix")]
    cases += [dict(unadj, k=k) for k in (2, 2.5, 3.5, 4)] + [dict(DEFAULTS, minUnits=0, minExcess=0), dict(DEFAULTS, minUnits=200, minExcess=40)]
    for _ in range(60):
        cases.append({"k": round(rng.uniform(1.5, 5), 1), "sigma": rng.random() < 0.7, "weekday": rng.choice(["none", "platform", "mix"]),
                      "minUnits": rng.choice([0, 20, 50, 100, 150]), "minExcess": rng.choice([0, 5, 10, 20, 30])})
    fx = [{"p": c, "alarms": sorted(f"{g}|{d}" for g, d in flags(**c)), "every": sorted(f"{g}|{d}" for g, d in flags(**c, all_dates=True)),
           "clusters": [[s_, o, e, n, gs] for s_, o, e, n, gs in clusters(flags(**c))], "eligible": eligible(c["minUnits"]),
           "noise": noise(c["k"], c["minUnits"])} for c in cases]
    out = {"sigma": {str(g): SIGMA[g] for g in groups}, "factors": {k: [v[w] for w in range(7)] for k, v in FACTORS.items()},
           "weeks": weeks, "cases": fx,
           "caught": {str(g): {str(k): [caught(k, g), caught(k, g, False)] for k in (2, 2.5, 3, 3.5, 4)} for g in groups}}
    p = HERE / "checks" / "fixtures.json"
    p.parent.mkdir(exist_ok=True)
    p.write_text(json.dumps(out, separators=(",", ":"), allow_nan=False), encoding="utf-8", newline="\n")
    print(f"wrote {len(fx)} fixture cases to checks/fixtures.json")
