"""Reproduce every number in memo_sep2015_returns.md from returns.db (built by build.py).

Usage:  python -I bridge_sep2015.py
Prints the 5-bar bridge (Aug -> Sep 2015 return-rate rise) and the "no shift in mix" checks,
then compares each figure with the value quoted in the memo.

Method (midpoint / Shapley split, so neither month is privileged):
  total change = sum_i ds_i * rbar_i   (mix)   +   sum_i sbar_i * dr_i   (rate)
  where s = share of units, r = return rate, d = Sep minus Aug, bar = average of Aug and Sep.
Segments for the bridge: Z = zero-price items (rrp <= 0), N = new articles (first sold that month),
C = carry-over articles. Mix is measured against C, so Z and N carry the whole mix effect.
C's rate change is split into the same Aug -> Sep change in 2014 (seasonality) and the rest.
"""
import sqlite3
from pathlib import Path

DB = Path(__file__).resolve().parent / "returns.db"
con = sqlite3.connect(DB.as_uri() + "?mode=ro", uri=True)  # as_uri escapes #, ? and % in folder names

MON = "SELECT * FROM orders_clean WHERE product_group IN (SELECT DISTINCT product_group FROM v_daily)"


def by(segment_sql, months, extra_cte=""):
    """{month: {segment: (units, returned)}} for the monitored groups."""
    sql = f"""WITH mon AS ({MON}) {extra_cte}
              SELECT substr(order_date, 1, 7) AS m, {segment_sql} AS seg,
                     SUM(quantity), SUM(return_quantity)
              FROM mon {'JOIN x USING (article_id)' if 'x AS' in extra_cte else ''}
              {'JOIN c USING (customer_id)' if 'c AS' in extra_cte else ''}
              WHERE substr(order_date, 1, 7) IN ({','.join('?' * len(months))})
              GROUP BY m, seg"""
    out = {m: {} for m in months}
    for m, seg, u, r in con.execute(sql, months):
        out[m][seg] = (u, r)
    return out


def split(a, b):
    """Midpoint mix and rate effects, in pp, per segment, between month dicts a and b."""
    ua, ub = sum(u for u, _ in a.values()), sum(u for u, _ in b.values())
    mix, rate = {}, {}
    for k in a.keys() | b.keys():
        u0, r0 = a.get(k, (0, 0))
        u1, r1 = b.get(k, (0, 0))
        s0, s1 = u0 / ua, u1 / ub
        p0, p1 = (r0 / u0 if u0 else 0), (r1 / u1 if u1 else 0)
        mix[k], rate[k] = (s1 - s0) * (p0 + p1) / 2 * 100, (s0 + s1) / 2 * (p1 - p0) * 100
    return mix, rate


def rate_of(d):
    return sum(r for _, r in d.values()) / sum(u for u, _ in d.values())


# ---------- the 5-bar bridge ----------
NEW = ", x AS (SELECT article_id, MIN(substr(order_date, 1, 7)) AS fm FROM mon GROUP BY article_id)"
SEG = "CASE WHEN COALESCE(rrp, 0) <= 0 THEN 'Z' WHEN fm = substr(order_date, 1, 7) THEN 'N' ELSE 'C' END"
d = by(SEG, ["2014-08", "2014-09", "2015-08", "2015-09"], NEW)
aug, sep = d["2015-08"], d["2015-09"]
R_aug, R_sep = rate_of(aug), rate_of(sep)
total = (R_sep - R_aug) * 100

rc = {m: d[m]["C"][1] / d[m]["C"][0] for m in d}
dr_c15, dr_c14 = (rc["2015-09"] - rc["2015-08"]) * 100, (rc["2014-09"] - rc["2014-08"]) * 100
ua, ub = sum(u for u, _ in aug.values()), sum(u for u, _ in sep.values())
sbar_c = (aug["C"][0] / ua + sep["C"][0] / ub) / 2
mix, rate = split(aug, sep)
r_c = (rc["2015-08"] + rc["2015-09"]) / 2 * 100
pm = lambda k: (sep[k][0] / ub - aug[k][0] / ua) * ((aug[k][1] / aug[k][0] + sep[k][1] / sep[k][0]) / 2 * 100 - r_c)  # noqa: E731

bars = {
    "Free-item (zero-RRP) mix": pm("Z") + rate["Z"],
    "More new styles": pm("N"),
    "New styles returned more": rate["N"],
    "Usual Aug -> Sep rise (2014, carry-over)": sbar_c * dr_c14,
    "Unexplained (like-for-like)": sbar_c * (dr_c15 - dr_c14),
}
assert abs(sum(bars.values()) - total) < 1e-9, "bars must add up to the total"

# The new-style rate bar depends on which month is the base: Aug base uses Sep shares, Sep base uses Aug shares.
dr_n = (sep["N"][1] / sep["N"][0] - aug["N"][1] / aug["N"][0]) * 100
nr_range = (aug["N"][0] / ua * dr_n, sep["N"][0] / ub * dr_n)

# ---------- "checked: no shift in mix" ----------
g_mix, g_rate = split(*by("product_group", ["2015-08", "2015-09"]).values())
v = by("CASE WHEN voucher_amount > 0 THEN 'v' ELSE 'n' END", ["2015-08", "2015-09"])
v_share = [v[m]["v"][0] / sum(u for u, _ in v[m].values()) * 100 for m in v]
FIRST = ", c AS (SELECT customer_id, MIN(order_date) AS fd FROM orders_clean GROUP BY customer_id)"
c_mix, _ = split(*by("CASE WHEN order_date = fd THEN 'new' ELSE 'repeat' END", ["2015-08", "2015-09"], FIRST).values())
p_mix, _ = split(*by("payment_method", ["2015-08", "2015-09"]).values())

# ---------- August dip and July comparison ----------
dip = dict(con.execute("""
    SELECT CASE WHEN order_date < '2015-08-01' THEN 'jul' WHEN order_date <= '2015-08-15' THEN 'aug_1_15'
                WHEN order_date <= '2015-08-28' THEN 'aug_16_28' ELSE 'other' END,
           1.0 * SUM(returned_units) / SUM(units)
    FROM v_daily WHERE order_date BETWEEN '2015-07-01' AND '2015-08-31' GROUP BY 1"""))

# ---------- report ----------
MEMO = [  # (label, computed, value quoted in the memo, decimals)
    ("Aug 2015 return rate %", R_aug * 100, 50.7, 1),
    ("Sep 2015 return rate %", R_sep * 100, 53.3, 1),
    ("Total rise, pp", total, 2.59, 2),
    *[(k, v, m, 2) for (k, v), m in zip(bars.items(), [0.25, 0.55, 0.46, 0.61, 0.72])],
    ("New styles combined, pp", bars["More new styles"] + bars["New styles returned more"], 1.0, 1),
    ("Explained share %", (1 - bars["Unexplained (like-for-like)"] / total) * 100, 72, 0),
    ("New-style rate bar, Sep base", min(nr_range), 0.36, 2),
    ("New-style rate bar, Aug base", max(nr_range), 0.55, 2),
    ("Carry-over rise 2015, pp", dr_c15, 1.67, 2),
    ("Carry-over rise 2014, pp", dr_c14, 0.77, 2),
    ("Like-for-like gap, pp", dr_c15 - dr_c14, 0.90, 2),
    ("New-style share Aug %", aug["N"][0] / ua * 100, 15, 0),
    ("New-style share Sep %", sep["N"][0] / ub * 100, 24, 0),
    ("Zero-price share Aug %", aug["Z"][0] / ua * 100, 1.1, 1),
    ("Zero-price share Sep %", sep["Z"][0] / ub * 100, 0.5, 1),
    ("Group mix, pp", sum(g_mix.values()), -0.2, 1),
    ("Rates within groups, pp", sum(g_rate.values()), 2.8, 1),
    ("Voucher share Aug % (units)", v_share[0], 8.6, 1),
    ("Voucher share Sep % (units)", v_share[1], 8.3, 1),
    ("New vs repeat customer mix, pp", sum(c_mix.values()), 0.0, 1),
    ("Payment-method mix, pp", sum(p_mix.values()), 0.0, 1),
    ("July 2015 return rate %", dip["jul"] * 100, 51.5, 1),
    ("1-15 Aug 2015 return rate %", dip["aug_1_15"] * 100, 52.5, 1),
    ("16-28 Aug 2015 return rate %", dip["aug_16_28"] * 100, 48.9, 1),
]
bad = 0
for label, got, memo, dp in MEMO:
    ok = round(got, dp) == round(memo, dp) or (memo == 0.0 and abs(got) < 0.05)
    bad += not ok
    print(f"{'OK ' if ok else 'XX '} {label:42s} {got:8.3f}   memo: {memo}")
print("All memo figures reproduced." if not bad else f"{bad} figure(s) differ from the memo.")
