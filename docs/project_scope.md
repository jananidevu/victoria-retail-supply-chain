# Project Scope: Victorian Retail Demand & Peak-Season Workforce Planning

**Author:** Janani Devu · **Version:** 2.1 (December 2026) · **Status:** Complete

---

## 1. Background and motivation

I work part-time in a retail distribution centre (DC) in Melbourne's north. Every year the floor sees the same pattern.
Volume climbs in October, spikes after Black Friday, and the site is short-staffed for two or three weeks while
labour-hire casuals are recruited and trained. Orders go out late, overtime runs high, and by mid-December the site
often has more casuals than it needs.

That is a planning problem, not a people problem, and planning problems can be fixed with data. This project uses 43
years of public ABS retail data to show **when** a Victorian DC's peak starts, **how big** it gets for different product
categories, and **how much money** a forecast-led labour plan saves compared with hiring reactively.

## 2. Stakeholder and decision

| | |
|---|---|
| **Primary stakeholder** | Operations / site manager of a Melbourne retail DC (apparel focus) |
| **Secondary** | Workforce planning, labour-hire agency account manager, finance |
| **Decision supported** | How many permanent and casual pickers to plan for each week of the year, and when to start booking casuals for the peak |
| **Decision timing** | Annual plan in July; peak bookings from September |

## 3. Business questions

| # | Question | Where answered |
|---|---|---|
| Q1 | How much has Victorian retail really grown once price rises are removed? | Notebook 02 §1 |
| Q2 | Which months are peak season, and how much busier than average are they, by category? | Notebook 02 §2 |
| Q3 | Has Black Friday moved the peak earlier? | Notebook 02 §3 |
| Q4 | How fast is online retail growing, and how does its peak differ? | Notebook 02 §4 |
| Q5 | Which forecasting method is accurate enough to plan labour on? | Notebook 03 |
| Q6 | What weekly headcount does an apparel DC need, and what does each staffing strategy cost? | Notebook 04 |
| Q7 | Is the recommendation robust to the uncertain assumptions? | Notebook 04 (sensitivity) |
| Q8 | How far ahead of sales do import containers arrive, and what does that mean for DC storage and receiving labour? | Notebook 05 |

## 4. Scope

**In scope**
- Victorian retail turnover, monthly, April 1982 – June 2025 (ABS 8501.0 Table 11), 21 industry series
- Price-adjusted (chain volume) quarterly turnover for Victoria (Table 9)
- Australian online retail turnover (Table 21)
- Seasonality, trend, Black Friday shift and online channel analysis
- Three forecasting models with rolling-origin back-testing
- Weekly workforce simulation for one representative apparel DC, with three staffing strategies and a sensitivity analysis
- An interactive Streamlit planning tool
- Port of Melbourne monthly container imports (Nov 2016 – Oct 2026), extracted from 120 PDF trade reports

**Out of scope**
- Data from any real company or site (the DC scenario is illustrative)
- Store-level, SKU-level or daily demand
- Rostering individual shifts, award interpretation, payroll

## 5. Data sources

| Source | Table | Frequency | Period | Licence |
|---|---|---|---|---|
| ABS *Retail Trade, Australia* (8501.0) | 11 – state × industry subgroup, current prices | Monthly | Apr 1982 – Jun 2025 | CC BY 4.0 |
| | 3 – by state, current prices | Monthly | Apr 1982 – Jun 2025 | CC BY 4.0 |
| | 9 – by state, chain volume measures | Quarterly | Sep 1983 – Jun 2025 | CC BY 4.0 |
| | 21 – online retail turnover (experimental) | Monthly | Jul 2013 – Jun 2025 | CC BY 4.0 |
| Port of Melbourne *Monthly Trade Reports* | Container trade (TEU) | Monthly | Nov 2016 – Oct 2026 | Public reports |

The ABS ceased this publication with the June 2025 release, so that is the latest data available.

## 6. Key assumptions

| Area | Assumption | Tested? |
|---|---|---|
| Retail turnover as a proxy for DC outbound volume | Sales seasonality = dispatch seasonality, shifted earlier | Lead is a slider in the app |
| Dispatch lead | 2–4 weeks (0.5 month) before sale | Adjustable 0–1 month |
| DC size and productivity | 12m units/year, 110 units/labour hour, 85% productive | Adjustable in the app |
| Labour costs | $36/h permanent, $47/h casual, 1.5x overtime capped at 15% | Adjustable in the app |
| Cost of lateness | $0.80 per unit-week late | Sensitivity $0.25–$1.50 |
| Reactive hiring | 2-week lag, new starters 60% productive for 2 weeks | Sensitivity 1–3 weeks |
| Black Friday | 1.45x dispatch intensity for 10 days, Nov+Dec total unchanged | Adjustable 1.0–2.0 |

## 7. Success criteria

| Criterion | Target | Result |
|---|---|---|
| Data quality | Zero gaps; tables reconcile | ✅ No gaps; tables agree to $0.2m |
| Forecast accuracy | Beat seasonal-naive benchmark on total retail | ✅ 1.9% vs 4.4% MAPE |
| Actionable output | Week-by-week headcount plan a manager can download | ✅ CSV + Streamlit app |
| Business value | Quantify saving of forecast-led planning | ✅ 7% vs reactive, 20% vs flat |
| Robustness | Recommendation holds across assumption ranges | ✅ Saving positive in all 12 scenarios |

## 8. Limitations and future work

- **Proxy data:** retail sales describe what shoppers buy, not what a specific DC ships. A real deployment would
  swap in the site's own order history; the code is written so that only the input series changes.
- **Weekly phasing:** apart from Black Friday, demand within a month is assumed flat.
- **Illustrative costs:** labour and lateness costs are realistic but not taken from a real site.
- **Port data** covers all containerised imports through Melbourne, not one retailer's supply chain.
- **Extensions:** use the ABS Monthly Household Spending Indicator to extend the series past June 2025; publish the
  planner on Streamlit Community Cloud.
