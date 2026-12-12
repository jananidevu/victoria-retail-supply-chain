"""Peak Season Planner - an interactive labour planning tool for Victorian retail DCs.

Run from the repository root:
    streamlit run app/peak_season_planner.py
"""
import sys
from pathlib import Path

import altair as alt
import pandas as pd
import streamlit as st

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))

from vicretail.seasonality import seasonal_index, workload_index, MONTHS  # noqa: E402
from vicretail.workforce import DCAssumptions, weekly_units, compare_strategies, black_friday  # noqa: E402

st.set_page_config(page_title="Peak Season Planner", page_icon="📦", layout="wide")


@st.cache_data
def load_groups() -> pd.DataFrame:
    return pd.read_csv(ROOT / "data/processed/vic_turnover_main_groups_monthly.csv",
                       index_col=0, parse_dates=True)


groups = load_groups()
CATEGORIES = ["Clothing & footwear", "Total retail", "Electronics", "Household goods",
              "Department stores", "Food"]

# ---------------------------------------------------------------- sidebar inputs
st.sidebar.header("Your distribution centre")
category = st.sidebar.selectbox("Main product category", CATEGORIES)
year = st.sidebar.selectbox("Planning year", [2027, 2028], index=0)
annual_units = st.sidebar.number_input("Units dispatched per year", 1_000_000, 100_000_000,
                                       12_000_000, step=500_000, format="%d")
pick_rate = st.sidebar.slider("Pick & pack rate (units per labour hour)", 40, 250, 110, 5)
lead = st.sidebar.slider("Dispatch lead before sale (months)", 0.0, 1.0, 0.5, 0.25,
                         help="0.5 ≈ stock leaves the DC 2-4 weeks before it sells")

st.sidebar.header("Costs")
perm_rate = st.sidebar.number_input("Permanent $/hour (incl. on-costs)", 20.0, 80.0, 36.0, 1.0)
casual_rate = st.sidebar.number_input("Casual labour-hire $/hour", 20.0, 90.0, 47.0, 1.0)
late_cost = st.sidebar.number_input("Cost of a unit shipped a week late ($)", 0.0, 5.0, 0.80, 0.05)

st.sidebar.header("Peak behaviour")
lag = st.sidebar.slider("Recruitment lag when hiring reactively (weeks)", 1, 4, 2)
bf_uplift = st.sidebar.slider("Black Friday dispatch intensity", 1.0, 2.0, 1.45, 0.05)

a = DCAssumptions(annual_units=annual_units, pick_rate=pick_rate, perm_rate=perm_rate,
                  casual_rate=casual_rate, late_cost_per_unit=late_cost,
                  recruit_lag_weeks=lag, black_friday_uplift=bf_uplift)

sales_idx = seasonal_index(groups[category].loc["2022":])
work_idx = workload_index(sales_idx, lead)
units = weekly_units(work_idx, year, a)
summary, sims = compare_strategies(units, a)
plan = sims["forecast-led"]

# ---------------------------------------------------------------- header + KPIs
st.title("📦 Peak Season Planner")
st.caption(f"Weekly labour plan for a Victorian **{category.lower()}** distribution centre, {year}. "
           f"Demand shape from ABS retail data (2022–2025). Black Friday {year}: "
           f"{black_friday(year):%a %d %b}.")

cost = summary["Total labour + delay cost ($m)"]
c1, c2, c3, c4 = st.columns(4)
c1.metric("Permanent pickers", f"{plan['perm_fte'].iloc[0]:.0f} FTE")
c2.metric("Peak casuals to book", f"{plan['casual_fte'].max():.0f} FTE",
          help=f"Week of {plan['casual_fte'].idxmax():%d %b}")
c3.metric("Saving vs reactive hiring", f"${(cost['reactive'] - cost['forecast-led']) * 1e3:,.0f}k",
          f"{(cost['reactive'] - cost['forecast-led']) / cost['reactive']:.1%}")
h2 = plan.loc[f"{year}-07-01":]
c4.metric("Start booking peak casuals by",
          f"{(h2[h2['casual_fte'] > 1].index[0] - pd.Timedelta(weeks=3)):%d %b %Y}"
          if (h2["casual_fte"] > 1).any() else "Not needed",
          help="3 weeks before the first week that needs casuals, to allow recruitment and training")

# ---------------------------------------------------------------- charts
left, right = st.columns([1.6, 1])
with left:
    st.subheader("Weekly headcount: forecast-led plan")
    df = plan.reset_index()[["week", "perm_fte", "casual_fte", "required_fte"]]
    long = df.melt("week", ["perm_fte", "casual_fte"], var_name="type", value_name="FTE")
    long["type"] = long["type"].map({"perm_fte": "Permanent", "casual_fte": "Casual (booked ahead)"})
    bars = alt.Chart(long).mark_bar(cornerRadiusTopLeft=2, cornerRadiusTopRight=2).encode(
        x=alt.X("week:T", title=None), y=alt.Y("FTE:Q", stack=True, title="Pickers (FTE)"),
        color=alt.Color("type:N", scale=alt.Scale(range=["#00b894", "#257de0"]), legend=alt.Legend(orient="top", title=None)),
        tooltip=[alt.Tooltip("week:T", title="Week of"), "type:N", alt.Tooltip("FTE:Q", format=".1f")])
    line = alt.Chart(df).mark_line(color="#191919", strokeWidth=1.5).encode(
        x="week:T", y="required_fte:Q",
        tooltip=[alt.Tooltip("week:T", title="Week of"), alt.Tooltip("required_fte:Q", title="Required FTE", format=".1f")])
    st.altair_chart((bars + line).properties(height=330), width="stretch")

with right:
    st.subheader("Seasonal workload")
    w = pd.DataFrame({"month": MONTHS, "index": work_idx.values})
    st.altair_chart(alt.Chart(w).mark_bar(color="#257de0", cornerRadiusTopLeft=2, cornerRadiusTopRight=2).encode(
        x=alt.X("month:N", sort=MONTHS, title=None), y=alt.Y("index:Q", title="Workload vs average month (1.0 = average)"),
        tooltip=["month", alt.Tooltip("index:Q", format=".2f")]).properties(height=330), width="stretch")

st.subheader("Compare staffing strategies")
show = summary.copy()
show.index = ["Flat team + overtime", "Reactive hiring", "Forecast-led (this plan)"]
st.dataframe(show.style.format({"Total labour + delay cost ($m)": "${:.2f}m", "Peak backlog (units)": "{:,.0f}",
                                "Unit-weeks late (m)": "{:.2f}", "Weeks with backlog": "{:.0f}",
                                "Peak casual headcount": "{:.0f}", "Overtime hours": "{:,.0f}"}),
             width="stretch")

st.subheader("Download the weekly plan")
out = plan[["units", "required_fte", "perm_fte", "casual_fte"]].round(1)
out["casuals_to_book"] = out["casual_fte"].apply(lambda x: int(-(-x // 1)))
out.index = out.index.strftime("%Y-%m-%d")
st.download_button("Download CSV", out.to_csv().encode(), f"labour_plan_{category.replace(' & ', '_').lower()}_{year}.csv",
                   "text/csv")
with st.expander("Assumptions and method"):
    st.markdown("""
* **Demand shape:** ABS *Retail Trade, Australia* Table 11, Victoria, seasonal index Jan 2022 – Jun 2025,
  shifted earlier by the dispatch lead to approximate warehouse outbound workload.
* **Black Friday:** dispatch in the 10 days after Black Friday is scaled by the intensity slider; Nov+Dec totals unchanged.
* **Strategies:** *Flat* = permanent team for the average week, overtime (max 15%) then backlog.
  *Reactive* = permanent team for a typical week, casuals hired after backlog appears (recruitment lag,
  60% productivity for 2 weeks). *Forecast-led* = same permanent team, casuals booked ahead from the forecast.
* All costs and rates are illustrative and editable; this is a planning model, not data from a real site.
""")
