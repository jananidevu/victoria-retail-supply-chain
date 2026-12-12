"""Turn a seasonal demand profile into a weekly warehouse labour plan and cost it.

Everything here is a transparent planning model with explicit, adjustable assumptions -
not measured data from any real distribution centre.
"""
from __future__ import annotations

from dataclasses import dataclass, asdict

import numpy as np
import pandas as pd


@dataclass
class DCAssumptions:
    annual_units: float = 12_000_000      # units dispatched per year (mid-size apparel DC)
    pick_rate: float = 110                # units picked & packed per labour hour
    hours_per_fte_week: float = 38        # ordinary hours
    productivity: float = 0.85            # share of paid hours that is productive
    perm_rate: float = 36.0               # $/hour, permanent incl. on-costs
    casual_rate: float = 47.0             # $/hour, labour-hire casual incl. agency margin
    overtime_mult: float = 1.5            # overtime premium on permanent rate
    max_overtime_share: float = 0.15      # overtime capped at 15% of permanent hours
    late_cost_per_unit: float = 0.80      # $ per unit dispatched a week late (expedite, lost sales)
    recruit_lag_weeks: int = 2            # reactive hiring: weeks from noticing backlog to start
    new_casual_productivity: float = 0.6  # reactive hires are less productive in first 2 weeks
    black_friday_uplift: float = 1.45     # dispatch intensity in the 10 days after Black Friday

    def to_dict(self):
        return asdict(self)


def black_friday(year: int) -> pd.Timestamp:
    """Black Friday = the day after the fourth Thursday of November."""
    nov1 = pd.Timestamp(f"{year}-11-01")
    first_thu = nov1 + pd.Timedelta(days=(3 - nov1.weekday()) % 7)
    return first_thu + pd.Timedelta(days=22)


def weekly_units(workload_idx: pd.Series, year: int, a: DCAssumptions) -> pd.Series:
    """Spread annual units over the days of `year` using a 12-month workload index
    (Jan..Dec, averaging 1.0), add the Black Friday dispatch spike, and sum to weeks."""
    # full Monday-Sunday weeks covering the year (the first/last week borrow a few days)
    start = pd.Timestamp(f"{year}-01-01"); start -= pd.Timedelta(days=start.weekday())
    end = pd.Timestamp(f"{year}-12-31"); end += pd.Timedelta(days=6 - end.weekday())
    days = pd.date_range(start, end, freq="D")
    month_units = a.annual_units * np.asarray(workload_idx) / 12
    per_day = pd.Series([month_units[d.month - 1] / d.days_in_month for d in days], index=days)

    # Black Friday: dispatch is concentrated in the ~10 days after BF; keep Nov+Dec total unchanged
    bf = black_friday(year)
    in_nd = (per_day.index.month >= 11) & (per_day.index.year == year)
    spike = (per_day.index >= bf) & (per_day.index < bf + pd.Timedelta(days=10))
    total_nd = per_day[in_nd].sum()
    per_day[spike] *= a.black_friday_uplift
    rest = in_nd & ~spike
    per_day[rest] *= (total_nd - per_day[spike].sum()) / per_day[rest].sum()

    wk = per_day.resample("W-SUN").sum()
    wk.index = wk.index - pd.Timedelta(days=6)  # label by week-commencing Monday
    return wk.rename("units")


def simulate(units: pd.Series, a: DCAssumptions, strategy: str) -> pd.DataFrame:
    """Week-by-week simulation of one staffing strategy.

    strategy:
      'flat'          - permanent team sized for the average week; overtime, then backlog
      'reactive'      - permanent team sized for a typical week; casuals hired after backlog
                        appears (recruitment lag, low productivity at first)
      'forecast-led'  - same permanent team; casuals booked ahead from the forecast and
                        trained before the peak (fully productive)
    """
    eff_hours = a.hours_per_fte_week * a.productivity           # productive hours per FTE
    req_fte = units / a.pick_rate / eff_hours                   # FTE needed to clear the week
    perm_fte = req_fte.mean() if strategy == "flat" else req_fte.quantile(0.5)

    rows, backlog = [], 0.0
    decisions = []          # reactive: casual level decided each week, effective after the lag
    casual_hist = []        # casual FTE actually on the floor, by week
    for i, (wk, u) in enumerate(units.items()):
        demand = u + backlog
        need_hours = demand / a.pick_rate
        perm_prod_hours = perm_fte * eff_hours

        casual_fte, casual_prod = 0.0, 0.0
        if strategy == "forecast-led":
            casual_fte = max(0.0, req_fte.iloc[i] * 1.03 - perm_fte)   # booked ahead, 3% buffer
            casual_prod = casual_fte * eff_hours
        elif strategy == "reactive":
            j = i - a.recruit_lag_weeks
            casual_fte = decisions[j] if j >= 0 else 0.0
            # people who joined in the last two weeks are still learning
            prev2 = min(casual_hist[-2:]) if len(casual_hist) >= 2 else 0.0
            new = max(0.0, casual_fte - prev2)
            casual_prod = (casual_fte - new) * eff_hours + new * eff_hours * a.new_casual_productivity
        casual_hist.append(casual_fte)

        gap = max(0.0, need_hours - perm_prod_hours - casual_prod)
        ot_hours = min(gap, perm_fte * a.hours_per_fte_week * a.max_overtime_share)
        capacity_units = (perm_prod_hours + casual_prod + ot_hours * a.productivity) * a.pick_rate
        shipped = min(demand, capacity_units)
        backlog = demand - shipped

        if strategy == "reactive":
            # the supervisor sizes the casual pool to what is visible on the floor *this* week
            # (this week's volume plus any backlog); the people arrive after the recruitment lag
            visible_fte = (u + backlog) / a.pick_rate / eff_hours
            decisions.append(max(0.0, visible_fte - perm_fte) if backlog > 0.02 * u
                             else max(0.0, u / a.pick_rate / eff_hours - perm_fte))

        cost = (perm_fte * a.hours_per_fte_week * a.perm_rate
                + casual_fte * a.hours_per_fte_week * a.casual_rate
                + ot_hours * a.perm_rate * a.overtime_mult
                + backlog * a.late_cost_per_unit)
        rows.append({"week": wk, "units": u, "required_fte": req_fte.iloc[i], "perm_fte": perm_fte,
                     "casual_fte": casual_fte, "overtime_hours": ot_hours, "shipped": shipped,
                     "backlog_units": backlog, "cost": cost})
    return pd.DataFrame(rows).set_index("week")


def compare_strategies(units: pd.Series, a: DCAssumptions) -> tuple[pd.DataFrame, dict]:
    sims = {s: simulate(units, a, s) for s in ["flat", "reactive", "forecast-led"]}
    summary = pd.DataFrame({
        s: {"Total labour + delay cost ($m)": d["cost"].sum() / 1e6,
            "Peak backlog (units)": d["backlog_units"].max(),
            "Unit-weeks late (m)": d["backlog_units"].sum() / 1e6,
            "Weeks with backlog": int((d["backlog_units"] > 0.01 * d["units"]).sum()),
            "Peak casual headcount": d["casual_fte"].max(),
            "Overtime hours": d["overtime_hours"].sum()}
        for s, d in sims.items()}).T
    return summary, sims
