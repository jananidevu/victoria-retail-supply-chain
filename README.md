# Victorian Retail Demand & Peak-Season Planning for Warehouses

**Using 40+ years of ABS retail data to tell a Melbourne distribution centre when to hire, when to ramp up, and when to schedule leave.**

![Python](https://img.shields.io/badge/Python-3.13-3776AB?logo=python&logoColor=white)
![pandas](https://img.shields.io/badge/pandas-data%20wrangling-150458?logo=pandas)
![statsmodels](https://img.shields.io/badge/statsmodels-forecasting-4B8BBE)
![Data](https://img.shields.io/badge/Data-ABS%208501.0-0B5394)

---

## Why this project

I work part-time in a retail distribution centre in Melbourne. Every year the same thing happens: volume
builds in October, explodes in November, and the floor is short-staffed because extra labour was booked too late.

Warehouses feel retail demand *before* shoppers do, because stock has to be picked and dispatched weeks ahead
of the sale. So I asked: **can public retail data tell a warehouse exactly when its peak starts, how big it
gets, and how far ahead to plan?**

## Key findings

| | Finding | What a warehouse should do |
|---|---|---|
| 📈 | **December sales are ~26% above an average month** for total Victorian retail, ~1.5x for clothing and ~1.4x for electronics. | Plan for roughly **+35% outbound volume in November and +20–25% in December** at an apparel DC. |
| 🛒 | **The peak has moved earlier.** Since 2019, November's share of the Christmas peak has risen from ~41% to 46–48% for electronics and from ~40% to ~44% for clothing (Black Friday). | Start the peak build in **October**, with Black Friday orders dispatched by mid-November. |
| 📉 | **February is the quietest month** in every retail category. | Schedule leave, stocktakes and racking maintenance in **January–February**. |
| 🧥 | **Mid-year bumps:** electronics jumps in June (EOFY sales) and clothing lifts in April–May (winter range). | Plan a smaller **mid-year ramp-up**, not just a Christmas plan. |
| 🔮 | **The pattern is predictable.** A Holt-Winters model forecast total retail with ~3.4% average monthly error on a 12-month backtest, beating a "same month last year" baseline. | Seasonal forecasts are reliable enough to book **labour hire 6–8 weeks ahead**. |

## Visual highlights

**Every category peaks in December, and some much harder than others**

![Seasonality heatmap](images/02_seasonality_heatmap.png)

**November is taking a bigger share of the Christmas peak (Black Friday effect)**

![Black Friday shift](images/04_black_friday_shift.png)

**What that means for an apparel distribution centre's workload**

![Apparel DC workload](images/07_apparel_dc_workload.png)

**12-month forecast of Victorian retail turnover**

![Forecast](images/06_forecast_total.png)

More charts (annual growth, pre- vs post-COVID seasonality, trend/seasonal decomposition) are in the
[notebook](notebooks/01_victoria_retail_peak_season_analysis.ipynb).

## Approach

1. **Data cleaning:** parsed the ABS time-series workbook (metadata rows plus 189 series) and kept the 21
   Victorian industry series from April 1982 onwards. I then reshaped it into a tidy long table.
2. **Seasonal index:** divided each month by its centred 12-month moving average and averaged the result by
   month. This removes growth and inflation so months can be compared fairly. I compared 2015–2019 with
   2022 onwards.
3. **Black Friday test:** tracked November's share of November + December turnover each year, by industry.
4. **Decomposition:** STL decomposition (robust, log scale) to separate trend from seasonality.
5. **Forecasting:** Holt-Winters exponential smoothing (damped additive trend, multiplicative seasonality),
   backtested on a 12-month holdout against a seasonal-naive benchmark.
6. **Warehouse translation:** converted the sales seasonal index into an outbound workload index, assuming
   dispatch runs 2–4 weeks ahead of sales. I then classified each month as *Quiet / Normal / Ramp-up / Peak*.

## Repository structure

```
victoria-retail-supply-chain/
├── data/
│   ├── raw/8501011.xlsx                        # ABS Table 11: retail turnover by state & industry
│   └── processed/
│       ├── vic_retail_turnover_monthly.csv     # tidy Victorian series (month, industry, turnover)
│       └── vic_retail_forecast_12m.csv         # 12-month forecast with approx. 95% range
├── images/                                     # charts used in this README
├── notebooks/
│   └── 01_victoria_retail_peak_season_analysis.ipynb
├── requirements.txt
└── README.md
```

## How to run

```bash
git clone https://github.com/jananidevu/victoria-retail-supply-chain.git
cd victoria-retail-supply-chain
pip install -r requirements.txt
jupyter notebook notebooks/01_victoria_retail_peak_season_analysis.ipynb
```

To update with the latest data, download Table 11 from the ABS
[Retail Trade, Australia](https://www.abs.gov.au/statistics/industry/retail-and-wholesale-trade/retail-trade-australia)
release, replace `data/raw/8501011.xlsx` and re-run the notebook.

## Limitations

- Turnover is in current dollars, so recent growth includes inflation. The seasonal index is unaffected.
- Retail sales are a **proxy** for warehouse volume, not a direct measure. The 2–4 week dispatch lead is an
  assumption that a real DC would calibrate against its own order history.
- The analysis uses the ABS release I downloaded, with data to June 2025.

## Next steps

- Add Port of Melbourne container data to see how far ahead of retail demand inbound freight peaks.
- Build a Power BI dashboard on the processed data for operations managers.
- Use inflation-adjusted (chain volume) series to separate real volume growth from price growth.

## Data source

Australian Bureau of Statistics, *Retail Trade, Australia*, cat. no. 8501.0, Table 11. Licensed under
[CC BY 4.0](https://creativecommons.org/licenses/by/4.0/).

---

**Janani Devu** · Master of Data Science, RMIT University ·
[LinkedIn](https://www.linkedin.com/in/janani-devu-861b84224) · jananidevu@gmail.com
