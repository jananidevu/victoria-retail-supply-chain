# Executive summary: Peak-season labour planning for a Melbourne apparel DC

*For: Site Operations Manager · Prepared by: Janani Devu · Based on ABS retail data to June 2025 and Port of Melbourne data to October 2026*

## The problem
Each year the peak arrives before the extra labour does. Casuals are booked once orders start backing up, they arrive
two weeks later, need training, and are then kept on into a quieter December.

## What the data says
1. **The peak now starts in November, not December.** Since 2019, November's share of the Christmas peak has grown
   from about 40% to 44% for clothing and from 41% to 46–48% for electronics. Online retail, now about 12% of all
   Australian retail, peaks in November.
2. **The peak is big and predictable.** Clothing sales run 1.5x an average month in December. Once converted to
   warehouse dispatch (2–4 weeks ahead of sales), that means about **+35% workload in November and +22% in December**.
   The pattern has barely changed in 15 years, and a Holt-Winters forecast predicts it with about 2% average monthly error for total retail
   (3.4% for clothing).
3. **Stock arrives about two months before it sells.** Import containers at the Port of Melbourne peak in
   September–October. An apparel DC builds up about 2.3 extra weeks of stock by late October, so receiving and
   storage peak *before* picking does.
4. **Real growth is slower than sales suggest.** Victorian retail grew about 5% a year in dollars since 2019 but only
   about 1.7% a year in volume. Plan headcount on units, not sales dollars.

## Recommendation
| When | Action |
|---|---|
| **July** | Lock the annual plan: ~62 permanent pickers (12m units/yr scenario) |
| **Early September** | Brief the labour-hire agency on peak numbers by week |
| **August** | Clear overflow storage before containers peak |
| **September–October** | Receiving and put-away peak; first picking casuals start (≈ 7–8 FTE); cross-train receivers to pick |
| **1–21 November** | Ramp to ≈ 21 casual FTE |
| **Black Friday week + following week** | Peak at ≈ 43 → 59 casual FTE |
| **December** | Step down to ≈ 11 casual FTE; release by Christmas |
| **January–February** | Quietest weeks: leave, stocktake, racking and system maintenance |

## Value
Compared with hiring reactively, a forecast-led plan saves about **$0.35m a year (≈7%)**, or about **20% of
October–December labour and delay cost**, and removes the Black Friday backlog completely. The saving was positive in
all 12 combinations of lateness cost and recruitment lag tested, and is largest when recruitment is slow and late
orders are costly.

## Try it
The interactive [Peak Season Planner](../app/peak_season_planner.py) recalculates the plan for any category, DC size,
pick rate or cost assumption and exports the weekly booking schedule as a CSV.

*All costs and DC parameters are illustrative assumptions, not data from a real site.*
