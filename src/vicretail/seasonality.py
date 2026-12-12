"""Seasonality measures used throughout the project."""
from __future__ import annotations

import numpy as np
import pandas as pd

MONTHS = ["Jan", "Feb", "Mar", "Apr", "May", "Jun", "Jul", "Aug", "Sep", "Oct", "Nov", "Dec"]


def seasonal_index(s: pd.Series) -> pd.Series:
    """Average ratio of each calendar month to its centred 12-month moving average.

    1.30 means that month is typically 30% busier than an average month of the same year.
    Using a ratio to a moving average removes growth and inflation from the comparison.
    """
    ma = s.rolling(12, center=True).mean()
    ratio = (s / ma).dropna()
    idx = ratio.groupby(ratio.index.month).mean()
    idx = idx / idx.mean()  # normalise so the 12 months average exactly 1.0
    idx.index = MONTHS
    return idx


def seasonal_index_table(df: pd.DataFrame, start: str, end: str | None = None) -> pd.DataFrame:
    """Seasonal index for every column of df over a period (rows = months)."""
    return df.loc[start:end].apply(seasonal_index)


def november_share(df: pd.DataFrame) -> pd.DataFrame:
    """November's share of combined November + December turnover, per year."""
    nov = df[df.index.month == 11].groupby(lambda d: d.year).sum()
    dec = df[df.index.month == 12].groupby(lambda d: d.year).sum()
    years = nov.index.intersection(dec.index)
    return nov.loc[years] / (nov.loc[years] + dec.loc[years])


def workload_index(sales_index: pd.Series | pd.DataFrame, lead_months: float = 0.5):
    """Convert a monthly sales index into an outbound warehouse workload index.

    Stock leaves the DC before it sells. A lead of 0.5 months (2-4 weeks) is modelled as a
    blend of this month's and next month's sales index; lead 0 returns the sales index.
    """
    nxt = np.roll(np.asarray(sales_index), -1, axis=0)
    out = (1 - lead_months) * np.asarray(sales_index) + lead_months * nxt
    if isinstance(sales_index, pd.DataFrame):
        return pd.DataFrame(out, index=sales_index.index, columns=sales_index.columns)
    return pd.Series(out, index=sales_index.index, name=getattr(sales_index, "name", None))
