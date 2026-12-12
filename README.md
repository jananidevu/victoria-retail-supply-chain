# 📦 Victorian Retail Demand & Peak-Season Workforce Planning

**How many pickers does a Melbourne distribution centre need each week, and when should it start hiring for Black Friday?**
An end-to-end analytics project: 43 years of ABS retail data + 10 years of Port of Melbourne container data →
seasonality & Black Friday analysis → back-tested forecasts → a costed weekly labour plan → an interactive planning app.

![Python](https://img.shields.io/badge/Python-3.13-3776AB?logo=python&logoColor=white)
![pandas](https://img.shields.io/badge/pandas-data%20wrangling-150458?logo=pandas)
![statsmodels](https://img.shields.io/badge/statsmodels-forecasting-4B8BBE)
![Streamlit](https://img.shields.io/badge/Streamlit-app-FF4B4B?logo=streamlit&logoColor=white)
![Tests](https://img.shields.io/badge/tests-pytest%20passing-2ea44f)
![Data](https://img.shields.io/badge/data-ABS%20%2B%20Port%20of%20Melbourne-0B5394)

---

## 1. Why I built this

I work part-time in a retail distribution centre in Melbourne. Every year I watch the same thing happen. Volume
climbs in October and explodes after Black Friday. The floor is short-staffed for weeks while casuals are recruited
and trained, and by mid-December there are more people than work.

That isn't bad luck. It's a **planning problem**, and planning problems can be solved with data. I wanted to answer
the questions my site manager actually asks, using only public data, and to turn the answer into something a manager
could use the next morning.

## 2. The business problem

| | |
|---|---|
| **Stakeholder** | Operations manager of a Melbourne retail DC (apparel) |
| **Decision** | Weekly permanent vs casual picker headcount, and when to start booking peak labour |
| **Cost of getting it wrong** | Late orders and overtime during the peak; paying idle casuals afterwards |
| **Success looks like** | A week-by-week plan that ships on time at lower cost than reactive hiring |

Full scope, assumptions and success criteria: **[docs/project_scope.md](docs/project_scope.md)**

## 3. Results at a glance

| Question | Answer |
|---|---|
| When is peak season? | **December sales are 1.26x an average month** (clothing 1.5x, department stores 1.7x). February is the quietest month in every category. |
| Has Black Friday moved the peak? | **Yes.** Since 2019 November's share of the Christmas peak rose from ~41% to 46–48% for electronics and from ~40% to ~44% for clothing. For a warehouse, the peak now **starts in early November.** |
| Is retail really growing? | **Much less than it looks.** Dollars grew ~5%/yr since 2019 but **real volume only ~1.7%/yr**. Plan capacity on units, not sales. |
| What about online? | Online rose from **2% to 12%** of Australian retail (2013–2025), and **online peaks in November**, not December. |
| Can we forecast it? | **Holt-Winters halves the error** of a "same month last year" guess: 1.9% vs 4.4% monthly error for total retail, across 6 back-tested years. |
| When does stock arrive? | Import containers at the Port of Melbourne peak in **Sep–Oct, about 2 months before sales**. An apparel DC builds up **~2.3 extra weeks of stock** by late October, so **receiving peaks in Sep–Oct and picking in Nov–Dec**. |
| What should the DC do? | Book casuals **ahead from the forecast**, starting in October. This saves **~7% a year vs reactive hiring (~20% of peak-quarter cost)** and **20% vs a flat team**, with zero late orders. |

## 4. Key visuals

**Sales in dollars vs real volume.** Most post-COVID "growth" is inflation, not more boxes to pick.

![Dollars vs volume](images/01_dollars_vs_volume.png)

**Every category peaks in December, some much harder than others**

![Seasonality heatmap](images/02_seasonality_heatmap.png)

**Black Friday is pulling the peak into November**

![Black Friday shift](images/03_black_friday_shift.png)

**Forecast accuracy across 6 back-tested financial years**

![Model comparison](images/05_forecast_model_comparison.png)

**Containers arrive about 2 months before shoppers buy, so the DC has two peaks**

![Inbound vs outbound](images/14_inbound_vs_outbound_labour.png)

**The forecast-led labour plan, and the backlog it avoids**

![Workforce plan](images/07_workforce_plan.png)

## 5. The Peak Season Planner app

An interactive Streamlit tool. A manager picks their product category, DC size, pick rate and labour costs, and gets a
weekly casual booking schedule, a cost comparison of three staffing strategies and a downloadable CSV.

![Peak Season Planner](images/09_peak_season_planner_app.png)

```bash
streamlit run app/peak_season_planner.py
```

## 6. Approach

| Stage | Notebook | What I did |
|---|---|---|
| **1. Data preparation** | [01_data_preparation](notebooks/01_data_preparation.ipynb) | Parsed 4 ABS workbooks with a reusable loader. Ran 7 quality checks (gaps, duplicates, reconciliation between tables, online ≤ total). Saved tidy CSVs. |
| **2. Demand patterns** | [02_demand_patterns](notebooks/02_demand_patterns.ipynb) | Compared current-price vs chain-volume growth. Built a seasonal index by industry, tested for the Black Friday shift, and analysed online growth and seasonality. |
| **3. Forecasting** | [03_forecasting](notebooks/03_forecasting.ipynb) | Compared seasonal-naive, Holt-Winters and SARIMA with **rolling-origin evaluation** over 6 financial years, measuring both monthly error and Nov+Dec peak error. |
| **4. Workforce plan** | [04_workforce_plan](notebooks/04_workforce_plan.ipynb) | Converted sales seasonality into weekly DC workload, including a Black Friday spike. Simulated 3 staffing strategies week by week with overtime, backlog and recruitment lag, then ran a sensitivity analysis. |
| **5. Inbound freight** | [05_port_inbound_analysis](notebooks/05_port_inbound_analysis.ipynb) | Extracted 120 monthly Port of Melbourne trade reports (PDF → data). Measured the container-to-sales lead time, the implied DC stock build-up, and inbound vs outbound labour peaks. |

**What makes this more than a notebook:**
- Reusable, tested code in [`src/vicretail/`](src/vicretail): ABS loader, seasonality, forecasting, workforce simulation (`pytest`: 6 tests).
- Honest model evaluation: rolling-origin back-tests, with COVID years excluded as test periods and explained.
- Business translation: findings expressed as headcount, dates and dollars.
- A one-page **[executive summary](reports/executive_summary.md)** written for a site manager.

## 7. Recommendations for a Melbourne apparel DC

| When | Action |
|---|---|
| July | Set the annual plan: ~62 permanent pickers for a 12m-unit DC; clear storage space before the inbound peak |
| Early September | Brief the labour-hire agency with week-by-week peak numbers |
| September–October | Containers peak: staff **receiving and put-away**. First picking casuals start and are trained; cross-train receivers to pick |
| November | Ramp to ~21 casual FTE, then **~59 in the week after Black Friday** |
| December | Step down to ~11 casual FTE and release by Christmas |
| January–February | Quietest weeks: schedule leave, stocktakes and maintenance |

## 8. Data

| Source | Table | Period |
|---|---|---|
| ABS *Retail Trade, Australia* (8501.0) | 11: turnover by state × industry subgroup (monthly) | Apr 1982 – Jun 2025 |
| | 3: turnover by state (monthly) | Apr 1982 – Jun 2025 |
| | 9: chain volume measures by state (quarterly) | Sep 1983 – Jun 2025 |
| | 21: online retail turnover (monthly) | Jul 2013 – Jun 2025 |
| Port of Melbourne *Monthly Trade Reports* | Full import/export, empty and total containers (TEU), extracted from 120 PDF reports | Nov 2016 – Oct 2026 |

The ABS ceased this publication with the June 2025 release, so that is the latest month available.
ABS data is licensed under [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/). Port figures are from the publicly
available Port of Melbourne monthly trade reports. Column definitions:
[docs/data_dictionary.md](docs/data_dictionary.md).

## 9. Limitations

- Retail sales are a **proxy** for warehouse volume. A real site would plug in its own order history, and the code is
  built so only the input series changes.
- The DC parameters and costs are realistic but **illustrative**, not from a real company. All of them are editable
  in the app.
- Within each month (apart from Black Friday), weekly demand is assumed to be even.

## 10. Next steps

- Extend the series past June 2025 using the ABS Monthly Household Spending Indicator.
- Deploy the planner on Streamlit Community Cloud.

## Repository structure

```
victoria-retail-supply-chain/
├── app/peak_season_planner.py          # Streamlit planning tool
├── data/
│   ├── raw/                            # ABS workbooks (Tables 3, 9, 11, 21) + Port of Melbourne TEU
│   └── processed/                      # tidy CSVs, back-test results, forecast, weekly plan
├── docs/
│   ├── project_scope.md                # problem, stakeholders, scope, assumptions, success criteria
│   └── data_dictionary.md
├── images/                             # charts used in this README
├── notebooks/                          # 01 → 05, run in order
├── reports/executive_summary.md        # one-page summary for a site manager
├── src/vicretail/                      # reusable, tested Python package
├── tests/test_vicretail.py
└── requirements.txt
```

## How to run

```bash
git clone https://github.com/jananidevu/victoria-retail-supply-chain.git
cd victoria-retail-supply-chain
pip install -r requirements.txt
jupyter notebook notebooks/           # run 01 → 05 in order
streamlit run app/peak_season_planner.py
pytest -q
```

---

**Janani Devu** · Master of Data Science, RMIT University ·
[LinkedIn](https://www.linkedin.com/in/janani-devu-861b84224) · jananidevu@gmail.com
