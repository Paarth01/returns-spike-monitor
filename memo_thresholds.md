# Return-spike alarm: keep the limit at k = 3, and what to do when it fires

*Data: DMC 2016 order lines from a European online fashion retailer, Jan 2014 – Sep 2015 (not Myntra data). Product group stands in for BT. The table uses the daily alarm in Returns_Monitor.xlsx before the weekday adjustment; only k = 3 was re-run with that adjustment.*

**Recommendation: keep the alarm at k = 3.** With the weekday adjustment, k = 3 raised **16 alarms** in Jan–Sep 2015. That averages about one every two weeks, but **10 came together in September** as one platform-wide rise. About 4 alarms would be expected even if nothing had changed. Dropping to k = 2.5 would triple the alarms, about a third of them from normal variation, only to catch a one-day jump 1 pp smaller.

**Decision needed:** approve k = 3, the "3 BTs in 7 days" cluster rule, and the owners in the playbook below.

## What k does
**k is the sensitivity dial.** A BT is flagged when its return % on a day is more than k times its usual day-to-day wobble above its own 8-week level.
- Higher k means fewer, bigger alarms.
- Smaller BTs wobble more, so they need bigger jumps to flag.
- The wobble is widened 1.0–1.5× for real-world noise. Without that, k = 3 would raise 51 alarms.
- A day must also have at least 50 units and at least 10 excess returns.

| k | Alarms Jan–Sep 2015 | Per week | Expected if nothing changed | In Sep 2015 | Largest BT: one-day jump caught* | Largest BT: week-long rise caught† |
|---|---|---|---|---|---|---|
| 2 | 112 | 2.9 | ~63 | 47 | 5.5 pp | 2.6 pp |
| 2.5 | 54 | 1.4 | ~17 | 28 | 6.5 pp | 3.0 pp |
| **3** | **18** | **0.5** | **~4** | **7** | **7.5 pp** | **3.4 pp** |
| 3.5 | 5 | 0.1 | ~1 | 4 | 8.5 pp | 3.9 pp |
| 4 | 2 | 0.05 | ~0 | 2 | 9.4 pp | 4.3 pp |

\*Caught about 4 times in 5, at average volume.
†This figure comes from a *separate weekly review* at the same k (README, *Monitoring cadence*). It is about 4.2 pp at 2015's noise level, and the weekly review's flags are not included in the alarm counts.

## Why 3, not 2.5 or 3.5
- **About the "expected" column.** The roughly 4 alarms at k = 3 are an expected count, not a list of which 4. The rest are real shifts, but not all of them need action: 5 were Sunday effects that the weekday adjustment removes, and 7 were September's platform-wide rise.
- **Capacity.** *Assumption, to confirm with the team:* one analyst completes about 2 full root-cause analyses a week.
  - k = 2 doesn't fit (2.9 a week).
  - k = 2.5 fits on average (1.4 a week), but about a third of its alarms would be normal variation, and September alone would bring 28.
  - So the choice between 2.5 and 3 is about **trust**: category managers should be able to believe every alarm, and the weekly review exists to catch sustained rises.
- **k = 3.5 goes too quiet.** It keeps 4 of the 7 September alarms but only **1 of the 11 from January to August**, and needs a jump 1 pp bigger. k = 3 already fits capacity, so going quieter buys nothing.

**At Myntra the arithmetic changes.**
- The chance rate is about 0.135% per *eligible* cell per day (a cell with 50+ units that day). If 5,000 brand × BT cells cleared that floor (an assumed count), k = 3 would raise about 7 chance alarms **a day**.
- So: alarm daily at BT level, and drill into brands only inside a flagged BT. Review brand × BT cells weekly. Rank alarms by excess returned units. Count the cluster rule in BTs.
- Returns arrive late, so compare each order day with its baseline *at the same age*.

## When an alarm fires
*A = monitor analyst, CM = category manager. Timings are proposals to agree.*

1. **Same day: is it one of many? (A)** If 3 or more BTs flag within 7 days, open one platform review and tell the Returns/CX lead. Don't send separate alarms to category teams. In September this would have meant one review from 2 Sep, not 10 alarms.
2. **Same day: is it the calendar, or the data? (A)** Compare with the same weeks last year. Check for a late or duplicated return feed, one bulk customer or order, or failed deliveries counted as returns.
3. **Same day: is it big enough? (A)** Size it as excess returned units × cost per return (cost from finance). Pass it to the CM if it ranks in the week's top 5, flags twice within 7 days, or also flags weekly.
4. **Within 2 working days: where is it? (A sends an evidence pack to the CM)** Drill down in this order: return reason → style → size → COD vs prepaid → pincode / courier / warehouse → new vs repeat customers.
5. **Within 48 hours of the evidence pack: fix it twice. (CM decides)**
   - **Interim:** a "runs small" note or a paused promotion (CM), or a QC hold (warehouse ops).
   - **Structural**, with a named owner and due date: a corrected size chart (brand / catalogue), a re-shoot (content), or vendor QC (sourcing).
   - Log both in `Action_Tracker`.
6. **Once post-fix orders are past their return window: did it work? (A with CM)** Flagged styles tend to fall back on their own, so the flagged week is not a fair baseline. Compare fixed styles with flagged styles still waiting in the fix queue, or roll fixes out in stages.

**Closing without action is a valid outcome.**
- **Closure code.** Every alarm gets one in `Anomaly_Log` within 5 working days: calendar/season, merged into platform review, mix (free items, new launches), data issue, below materiality, or action taken.
- **Reopen** if the same BT flags again within 14 days, or also flags weekly.
- **Escalate** to the Returns/CX lead for a platform event, an excess cost above an agreed weekly amount, or a fix past its due date.
- **Re-tune k every quarter.** If most alarms close without action, raise it. If a monthly review finds a rise the alarm missed, lower it.

*Workings: Returns_Monitor.xlsx (`Params`, `Flag_Counts`, `Flags_Pivot`); `alarm_counts.py` reproduces the table's alarm counts and one-day figures (not the week-long column); README sections Monitoring cadence and Findings; memo_sep2015_returns.md.*
