# Data dictionary

All processed files are created by `notebooks/01_data_preparation.ipynb` (and 03/04 for model outputs) from the
raw ABS workbooks in `data/raw/`. Money values are Australian dollars, millions, current prices unless stated.

## Raw files (`data/raw/`)

| File | ABS table | Description |
|---|---|---|
| `8501011.xlsx` | Table 11 | Retail turnover by state and industry subgroup, original, monthly |
| `850103.xlsx` | Table 3 | Retail turnover by state, monthly (original, seasonally adjusted, trend) |
| `850109.xlsx` | Table 9 | Retail turnover by state, chain volume measures, quarterly |
| `8501021.xlsx` | Table 21 | Online retail turnover, Australia, monthly (experimental series) |
| `port_of_melbourne_monthly_teu.csv` | – | Port of Melbourne container trade, extracted from 120 monthly PDF trade reports (see below) |

### `port_of_melbourne_monthly_teu.csv`
| Column | Description |
|---|---|
| month | First day of the month |
| full_overseas_imports_teu | Full containers imported from overseas (TEU) |
| full_overseas_exports_teu | Full containers exported overseas (TEU) |
| total_full_teu | All full containers incl. Bass Strait and coastal (TEU) |
| total_empty_teu | Empty containers (TEU) |
| total_containers_teu | Full + empty (TEU) |

## Processed files (`data/processed/`)

### `vic_turnover_by_industry_monthly.csv`
| Column | Type | Description |
|---|---|---|
| month | date | First day of the month |
| industry | text | ABS industry (sub)group, e.g. "Clothing retailing", "Total (Industry)" |
| turnover_aud_m | float | Turnover, $m, original (not seasonally adjusted) |

### `vic_turnover_main_groups_monthly.csv`
Wide version with one column per main group: `Total retail`, `Food`, `Household goods`, `Clothing & footwear`,
`Department stores`, `Other retailing`, `Cafes & takeaway`, `Electronics` ($m, monthly).

### `vic_turnover_nominal_vs_volume_quarterly.csv`
| Column | Type | Description |
|---|---|---|
| quarter | period | Calendar quarter, e.g. 2024Q4 |
| current_prices_aud_m | float | Sum of monthly turnover in the quarter ($m) |
| chain_volume_aud_m | float | ABS chain volume measure ($m, reference year prices) |
| implied_price_index | float | current ÷ volume × 100 |

### `aus_online_retail_monthly.csv`
| Column | Type | Description |
|---|---|---|
| month | date | First day of the month |
| online_aud_m | float | Online retail turnover, Australia ($m) |
| total_retail_aud_m | float | Total retail turnover, Australia ($m) |
| online_share | float | online ÷ total |

### `forecast_backtest_results.csv`
| Column | Description |
|---|---|
| model | Seasonal naive, Holt-Winters or SARIMA |
| test_fy | Financial year forecast (Jul–Jun), e.g. FY24 |
| MAPE | Mean absolute % error over the 12 months (0.019 = 1.9%) |
| peak_error | Absolute % error of November + December combined |
| series | Total retail, Clothing & footwear, Electronics or Food |

### `vic_total_retail_forecast_12m.csv`
12-month Holt-Winters forecast of Victorian total retail with a band of ± 2 × back-test error.

### `weekly_labour_plan_2027.csv`
| Column | Description |
|---|---|
| week_commencing | Monday of the planning week |
| units | Units to dispatch that week (scenario DC) |
| required_fte | Productive pickers needed to clear the week |
| perm_fte | Permanent pickers (constant) |
| casual_fte | Casual pickers booked for the week |
| casual_headcount_to_book | casual_fte rounded up to whole people |
