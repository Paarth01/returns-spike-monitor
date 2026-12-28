# Evidence pack: product group 4, the most-flagged group

*Data: DMC 2016 order lines from a European online fashion retailer, Jan 2014 – Sep 2015 (not Myntra data). Product group stands in for BT. Every figure here was recomputed independently. Colour and payment codes are undocumented.*

## Bottom line
- **Not one broken product. A pattern the monitor misreads, plus two product hotspots.** Group 4 sells big, full-price launch waves into a season when its returns run high anyway. The monitor compares those days against an 8-week baseline full of discounted carry-over stock. **Recent launches supply most of the excess on 7 of its 8 flag days.**
- **Two product issues worth acting on:**
  - **i1001165 in colour 1111** (high confidence): returned **72.6%** of the time, against 56.3% for the same article in its other colours. The gap holds in every size and every week, at the same price.
  - **i1001148** (medium confidence): returned **76.2%** of the time in every size and colour, against 59.5% for the other launches.
  
  A third, i1001158, is borderline and on watch.
- **"Repeat anomaly" overstates it.** About 3 flags would be expected from group 4's own day-to-day variation, and it had 7. That is more than chance (P ≈ 0.03), but group 5 has the same profile and 5 flags. Call it "the most-flagged group, with group 5 close behind".
- **Confidence: medium overall.** The colour hotspot is statistically solid, but this data can't say whether the cause is the product image or a defect. That needs return reasons.

## What spiked: group 4's 8 flag days

| Day | Units · return % vs baseline | What drove it | Type |
|---|---|---|---|
| 2014-06-30 Mon | 211 · 63.5% vs 47.2% | Broad, with no article or customer concentration. It falls on a half-year-end day when the data extract overwrote the device field on **every** order. | **Data-suspect** |
| 2014-09-09 Tue | 173 · 61.8% vs 47.9% | New article i1001256 (6 days old): 84% returned (n=32), against 58% on its other days. Without it, no flag. | Single launch |
| 2014-11-15 Sat | 390 · 62.8% vs 52.0% | Platform-wide day (other groups +3.2 pp), plus new article i1001284 (3 days old) at 64% against 42%. | Platform + launch |
| 2015-01-01 Thu | 96 · 70.8% vs 52.4% | New Year's Day, low volume. The Nov–Dec 2014 launch wave was lifted. | Holiday + launch wave |
| 2015-01-25 Sun | 223 · 67.7% vs 53.8% | The same Nov–Dec 2014 wave (2–3 months old) at 70.4% against 57.7%. Borderline once group 4's own Sunday pattern is used. | Weekday + launch wave |
| 2015-04-13 Mon | 177 · 67.8% vs 52.8% | New article i1001141 (13 days old): 80% returned against 56% on its other days, 74% of the day's excess. Size-bracketing was high that day. | One-day launch blip |
| 2015-09-11 Fri | 201 · 62.2% vs 49.8% | Launches were 61% of units, against 24% in the baseline window. i1001165 = 46% of the excess. Clears the limit by only 0.06 pp. | Launch mix (marginal) |
| 2015-09-19 Sat | 202 · 64.9% vs 50.8% | Inside the September platform rise. Launches were 64% of units. | Launch mix + platform |

## Where it concentrates: September 2015 launches
- **The 13 articles first sold 15 Aug – 30 Sep** were returned at **60.1%** (n = 4,428), against 47.1% for carry-over stock (n = 3,636).
- **About 57% of that gap is price mix.** The launches are 99% full price; carry-over is mostly discounted, and discounted items are returned less. At full price the launch premium is **+5.6 pp** (95% CI about 2–9). That is in the upper part of the range across groups, but below group 4's own Aug–Sep 2014 launches (+7.8 pp).
- **Where September's rise came from.** Of group 4's +9.3 pp rise from August to September, about **6.4 pp** came from the launch set and about **2.8 pp** from older articles' own rate rising.

| Hotspot | Return rate | Compared with | Confidence | Reading |
|---|---|---|---|---|
| **i1001165, colour 1111** | **72.6%** (n=274) | 56.3% for its other colours (n=591) | **High** (p ≈ 3×10⁻⁵ after correction) | Every size and week, same price, a colour code new to the retailer. Points to an image or quality issue with this variant. |
| i1001148 | 76.2% (n=151) | 59.5% for the rest of the launch set | Medium that it's real; low on the cause | Elevated in **every** size, colour and week, so an article-wide problem: page content, quality, or the whole style fitting differently. See below. |
| i1001158 | 70.0% (n=160) | 59.7% for the rest of the launch set | Low | Borderline. Normal for its first 2 weeks, high afterwards. See below. |
| i1001165 fit | 15 of 16 post-return size swaps went *smaller* | 74% smaller for group 4 overall | Low | Hint that it runs large. A hypothesis only. |
| i1001166, size 36 | 82% (51 of 62) | 56% for its other sizes | Watch | Not significant after correction. Re-test with more data. |

## Follow-up: i1001148 and i1001158
Both articles are full price at 49.99, launched in late August 2015, with about 150 units each. Every figure here was recomputed by an independent checker.

**i1001148: likely a real problem with the whole article.**
- **Not tied to any one variant.** Returns are high in all 6 sizes (71–84%), all 4 colours, every week since launch, and among both new and repeat buyers. They are high in orders where the customer chose a single size and colour (74.5% against 53.6%).
- **Not explained elsewhere.** No customer concentration (the top customer holds 2.6% of returns). Its sister styles are normal: neighbour i1001147 is at 51%. Its colour codes are common across the retailer.
- **Customers reject it rather than swap sizes.** Only 1 of 115 returns was followed by a purchase in another size, where about 4 would be expected. That fits rejecting the style itself more than a size problem, but the evidence is weak.
- **It tends to lose side-by-side comparisons.** It is often ordered alongside i1001147 in the same size, and when one of the two goes back it is usually i1001148 (7 orders against 1, small n).
- **Likely cause:** something affecting every variant. The product page may not match the product, the material or quality may disappoint, or the whole style may fit differently. A single wrong size or colour is ruled out.
- **Caveats.** It is the highest of 13 launches. Normal article-to-article variation alone would put one of 13 launches this high about 25–34% of the time. Its last 10 days were 87.5% returned (n=40); without them the gap shrinks from +16.6 to +12.5 pp (CI roughly 3–21).
- **Lead.** i1001144 (launched June 2015) was also high in every colour (72.7%, n=440). Check whether the two share a supplier or sub-line.

**i1001158: borderline. Watch, don't act.**
- **Not explained by the usual cuts.** No size or colour stands out after correction. Bracketing explains only about 1.2 of the 10.3 pp excess. There is no customer concentration, and its sister styles are mixed.
- **The excess is all in time.** Its first 14 days ran at the launch norm (61.5%, the same as peers on those dates). After that it ran at 78.0% (n=82) against 59.7% for peers. That split was chosen after looking at the data.
- **Part of the late rise is who was buying.**
  - Late buyers had higher past return rates.
  - Most of the excess sits in the non-BPRG payment codes, at 78% against 48% for peers (n=41). These codes are undocumented and the pattern was found after the fact.
- **Whether it's an outlier depends on the comparison.** p is about 0.11 when i1001148 is counted in the normal launch spread and about 0.05 when it isn't. About 1 in 5 comparable group-4 launches had an excess this large.
**What changed around 10–11 September? Checked: nothing the two articles share.**
- **10–11 Sep doesn't hold up as a break.** That date was chosen after looking at the data. On 11 Sep the whole launch set spiked for one day (71% returned, against about 48% on the days either side), and the two articles had 14 of 15 units returned that day. That single day made the before/after split look stronger than it is.
- **The two articles changed at different times.**
  - **i1001148** was flat through 24 Sep (73.5%, n=49, the same as before 11 Sep). Its rise is a 6-day burst on 25–30 Sep: 22 of 23 units returned, from 19 different customers. Its sister style i1001147 also jumped that week (45% → 67%, n=33), while other launches stayed around 60%. This pattern was found after looking at the data, but it is a lead: something around 25 Sep may have affected both sister styles.
  - **i1001158** climbed gradually from early September: weekly 56% → 67% → 82% → 77% → 71%, while its peers stayed at 58–61%. The best-fitting break is about 6 Sep, but any date from 2 to 11 Sep fits. It isn't significant once you correct for searching over dates and articles. Among 75 group-4 launches, one rise this large would be expected about 23% of the time.
- **Supply side: nothing found.** No price change; no change in which sizes or colours sold; no unusual wave of new colours or sizes across the retailer. i1001148 added two colours on 7 Sep, and they were returned at the same rate as its original colours. (rrp never changes for any article in this data, so a reprice could only show up in the price paid, and none did.)
- **Demand side: nothing found.** Buyer history, payment, device, voucher and basket mix explain none of i1001148's rise and at most a third of i1001158's.
- **Late-September note.** i1001158's sales almost stopped after 25 Sep: 7 units against about 20 expected, and half its SKUs made their last sale between 22 and 27 Sep. That could be stock running out or a delisting. It came after the return rise, so it can't have caused it.
- **What to ask the teams instead:**
  - for i1001158, what changed between 2 and 11 Sep (a new stock lot, a page or image edit, a size-chart change);
  - for i1001148 *and* i1001147, what happened around 25 Sep.
  
  Confirming any of this needs the content-change log and inbound lot records, which this data doesn't have.

## What it is not
- **Not one customer or bulk order.** The top customer was 6–19% of a day's excess, and the largest basket was 10 units.
- **Not serial returners.** They are 8.4% of group-4 units against 8.7% platform-wide, and they don't cluster on flag days.
- **Not a wrong size chart.**
  - No size stands out after correcting for multiple tests.
  - After a return, customers swap to a different size equally often for launches and carry-over (about 3.9%).
  - Group 4 does have a steady size gradient: size 34 is returned 57.2% of the time, size 44 48.5%. That is a standing fit question, not what drives the flags.
- **Not bracketing**, apart from one article. Launches and carry-over are bracketed equally often at full price (31% vs 31%), and the excess appears in non-bracketed lines too. The exception is i1001160, whose excess sits entirely in bracketed orders.
- **Not who bought.** Adjusting for buyers' past return rates leaves the launch premium unchanged.

## Recommended actions (owners illustrative)
1. **i1001165 colour 1111** *(category manager, with content and sourcing)*.
   - *Interim, within 48 h:* compare the product images and colour description with a stock sample, and pause promotion of that colour.
   - *Structural:* fix the content if it misleads; otherwise QC the colour batch with the vendor.
   - At Myntra, pull its return reasons first.
2. **i1001148** *(category manager, with content and sourcing)*.
   - *Within 48 h:* compare the product page (images, colour names, fabric, description) with a physical sample in all 4 colours, and hold paid promotion until that's done.
   - *Structural:* QC a sample of returned units (defective or as new?), then reshoot or rewrite the page, or raise a vendor QC claim.
   - **Don't change the size chart**: no size stands out.
   - At Myntra, pull its return reasons first.
3. **i1001158** *(analyst)*. Keep it on watch and re-test at about 300 units. Ask the catalogue and inbound teams what changed between 2 and 11 Sep. For i1001148, ask what happened around 25 Sep, and include its sister style i1001147.
4. **i1001165 fit** *(category manager)*. Collect fit-related return reasons or reviews before touching the size chart.
5. **Close 2015-04-13 and 2015-01-01 without action** *(analyst)*: a one-day launch blip and a holiday. Re-open if either repeats.
6. **Data owner:** explain why the device field is "5" on every order on 2014-06-30, 2014-12-31 and 2015-06-30. Until then, group 4's largest flag (2014-06-30) is data-suspect.

## What this means for the monitor
- **Don't widen group 4's limit to silence it.** Setting its σ_z to its full spread would cut its flags from 7 to 1 and **drop September 2015**, its one genuine sustained shift (28 of 30 days above baseline).
- **Compare launches with like-for-like stock.** Use full-price comparables or past launches, not a baseline full of markdowns. Otherwise markdown mix inflates launch alerts by about 7 pp.
- **Use a seasonal check for winter-peaking groups (4 and 5).** Group 4's days sit above its baseline 69% of the time from September to January, against 45% from February to August.
- **Judge launch hotspots against the group's own launch history, not a pooled test.** Launches naturally differ by about 8 pp, so testing one launch against the rest of the launch set makes it look more unusual than it is. For example, review any launch above the 90th percentile of its group's past launches (69% for group 4) once it reaches 100 units.
- **Detect sustained shifts with the weekly review** (or an EWMA/CUSUM on excess returns). A single-day chart flagged September 2015 for group 4 only once, although most days ran high.

*Workings (scratch scripts, read-only on returns.db): drill-down lenses A–C and their verifications. Logged in `Anomaly_Log` and `Action_Tracker` (G4-1, G4-2).*
