# September 2015: 10 return alarms, one platform-wide rise, four changes to the monitor

*Data: DMC 2016 order lines from a European online fashion retailer, Jan 2014 – Sep 2015 (not Myntra data). Product group stands in for BT.*

**What happened.** The daily monitor raised 16 alarms between January and September 2015. Ten of them came in September, across 6 product groups.

**The answer: these were not 10 separate problems.** They were one rise across the whole platform. In the 16 monitored groups, the share of units returned rose from **50.7% of August orders to 53.3% of September orders**. That is **+2.59 percentage points (pp)**, or about 3,000 more returned units than August's rate would have produced. About 72% of the rise is explained:
- **New styles, ≈1.0 pp.** These are styles first sold that month, probably the autumn launch. There were more of them, they are returned about 6–7 pp more often than carry-over styles, and their own return rate also rose.
- **The usual August-to-September rise, 0.61 pp**, the same pattern carry-over styles showed last year.
- **Fewer free (zero-price) items, 0.25 pp.** These are rarely returned, so when fewer shipped the average rose, even though no item was returned more often.

The remaining **0.72 pp** is carry-over styles returning more than last year's pattern predicts. The rise appears in both new and repeat customers and in 9 of the 11 larger groups. It does not appear in the largest group, which stayed flat.

**So what.** The part worth acting on is **new styles' return rate**. The seasonal and free-item effects need no action, and changes 1–2 below stop the monitor from chasing them. **What I need from you:**
1. Agree that alarms in the same week across several groups become one platform review.
2. Approve a pull of return reasons and return-created dates for September's top new styles.

**What moved return % from August to September orders (pp)**

| Driver | pp | How it's measured |
|---|---|---|
| Free-item mix | 0.25 | Zero-price items are ~8% returned, vs ~51–54% for everything else; they fell from 1.1% to 0.5% of units |
| More new styles | 0.55 | New styles grew from 15% to 24% of units |
| New styles returned more | 0.46* | Their own return rate rose |
| Usual Aug → Sep rise | 0.61 | Carry-over styles rose 0.77 pp last year, weighted by their ~80% share of units |
| **Unexplained** | **0.72** | Carry-over styles rose 1.67 pp this year vs 0.77 pp last year; that 0.90 pp gap, weighted by their share of units |
| **Total** | **2.59** | |

\*The split between "more new styles" and "new styles returned more" depends on which month you start from: this bar ranges from 0.36 to 0.55. The table shows the average of the two. Read the two new-style bars together, as ≈1.0 pp.

**Checked: no shift in mix.** None of these moved the total by changing *what was sold or who bought*:
- product-group mix (−0.2 pp, while rates within groups rose +2.8 pp);
- vouchers (voucher share 8.6% → 8.3%);
- new vs repeat customers (~0);
- payment method (~0).

Discount depth is already inside the new-style bars, because new styles sell almost entirely at full price.

**Caveats**
- **Not Myntra data.** It has no brand, return reason, pincode or warehouse, and a ~52% base return rate, so read effects as relative, not as levels.
- **August was low, not just September high.** From 16 to 28 August, during heavier discounting, the platform ran at 48.9%, against 52.5% in early August and 51.5% in July. September (53.3%) is about 1.7 pp above July. So part of the August-to-September "rise", and possibly part of the unexplained 0.72 pp, is August's dip unwinding.
- **At Myntra this rise would show up late.** Returns arrive with a lag, so an order-date monitor sees September's rise only as the returns come in. Compare each order day with its baseline *at the same age*.
- **Alarm counts depend on method; the September cluster doesn't.** Three September alarms clear their limit by less than 0.35 pp, and one (group 5, Sunday 20 Sep) disappears against a same-weekday baseline. Treat those as low confidence. Last year's comparison is approximate, because the data starts in Jan 2014.

**What I'd do next**
- **On this data:** check whether a 0.90 pp year-on-year gap is unusual by comparing the other month pairs in 2014–15.
- **At Myntra, first week:**
  - Return reasons (size/fit, quality, wrong item) for the new styles with the most excess returns.
  - Return-created dates, to see whether the extra returns came in one burst (a process event) or across the normal return window.
  - The 0.72 pp split by COD vs prepaid and by warehouse/courier.

**What the monitor should change (priority order)**
1. **One review per platform-wide rise** *(monitor analyst, now)*. When 3 or more groups flag within 7 days, open one platform review and compare against the same weeks last year before contacting category teams. Here, that means one review from 2 Sep instead of 10 alarms. The 3-groups-in-7-days threshold is a starting point to tune.
2. **Season-aware baseline** *(monitor analyst, before the next launch)*. In early September the 8-week baseline is built only from July and August orders, so it lags at a season change. Show same-period-last-year return % next to every alarm.
3. **Track new styles separately** *(analyst builds it; category teams act)*. Each week, send the top new styles by excess returns, with their return reasons, to the category team.
4. **Report return % on paid items only** *(monitor analyst)*. Count zero-price lines (probably free gifts; the data doesn't say) separately.

*Already done:* the weekday adjustment scales each group's baseline by a platform-wide weekday factor estimated on 2014 (Sunday 1.024, Thursday 0.993; σ_z unchanged; re-estimate the factors each year). It removed 5 of 7 Sunday alarms and surfaced 3 weekday ones, all marginal (0.06–0.34 pp over the limit), taking alarms from 18 to 16. A factor standardised for group mix (Sunday 1.030, Thursday 0.991) gives 17 alarms, 11 in September. Chance alone would produce about 4 over this period, but 10 of the 16 came in one month, so plan review capacity for bursts, not the average.

*Workings: `bridge_sep2015.py` reproduces the breakdown and mix figures from returns.db and checks each one against the memo. `alarm_counts.py` reproduces the alarm counts (16 alarms, 10 in September across 6 groups, the weekday factors, the three alarms under 0.35 pp); the workbook's Monitor_Daily shows the flags before the weekday adjustment (7 in September). Logged in Anomaly_Log (the Sep 2015 platform row). Group 4 drill-down: evidence_group4.md.*
