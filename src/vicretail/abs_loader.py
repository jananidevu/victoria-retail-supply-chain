"""Readers for ABS time-series workbooks (Retail Trade, Australia, cat. 8501.0).

Every ABS time-series spreadsheet has the same layout: a `Data1` sheet whose first
row holds series descriptions ("Turnover ;  Victoria ;  Clothing retailing ;"),
followed by nine metadata rows (unit, series type, frequency, series ID ...) and
then one row per period. These helpers turn that layout into tidy pandas objects.
"""
from __future__ import annotations

from pathlib import Path

import pandas as pd

META_ROWS = 10  # description row + 9 metadata rows


def read_abs_series(path: str | Path, sheet: str = "Data1") -> tuple[pd.DataFrame, pd.DataFrame]:
    """Return (values, metadata) for an ABS time-series workbook.

    values   : DataFrame indexed by period start date, one column per Series ID.
    metadata : DataFrame indexed by Series ID with description, unit, series type, etc.
    """
    raw = pd.read_excel(path, sheet_name=sheet, header=None)
    meta = raw.iloc[:META_ROWS, 1:].T
    meta.columns = ["description"] + [str(c).strip() for c in raw.iloc[1:META_ROWS, 0]]
    meta = meta.set_index("Series ID")
    meta["description"] = meta["description"].astype(str)

    values = raw.iloc[META_ROWS:, :].copy()
    values.columns = ["period"] + list(meta.index)
    values["period"] = pd.to_datetime(values["period"])
    values = values.set_index("period").apply(pd.to_numeric, errors="coerce")
    return values, meta


def description_part(desc: str, i: int) -> str:
    """Split 'Turnover ;  Victoria ;  Clothing retailing ;' and return part i (stripped)."""
    parts = [p.strip() for p in desc.split(";") if p.strip()]
    return parts[i] if i < len(parts) else ""


def select(values: pd.DataFrame, meta: pd.DataFrame, *, state: str | None = None,
           series_type: str = "Original", name_part: int = 2) -> pd.DataFrame:
    """Select series for one state and series type, renaming columns to the industry name."""
    m = meta[meta["Series Type"] == series_type]
    if state is not None:
        m = m[m["description"].apply(lambda d: description_part(d, 1) == state)]
    out = values[m.index].copy()
    out.columns = [description_part(d, name_part) for d in m["description"]]
    return out


def load_state_industry(path: str | Path, state: str = "Victoria") -> pd.DataFrame:
    """Table 11: monthly turnover ($m, original) by industry subgroup for one state."""
    values, meta = read_abs_series(path)
    return select(values, meta, state=state)


def load_state_totals(path: str | Path, series_type: str = "Original") -> pd.DataFrame:
    """Table 3 (current prices, monthly) or Table 9 (chain volume, quarterly): totals by state."""
    values, meta = read_abs_series(path)
    return select(values, meta, series_type=series_type, name_part=1)


def load_online(path: str | Path, series_type: str = "Original") -> pd.DataFrame:
    """Table 21: Australian online retail turnover ($m) - food, non-food and total."""
    values, meta = read_abs_series(path)
    m = meta[meta["Series Type"] == series_type]
    out = values[m.index].copy()
    out.columns = [description_part(d, 2).replace("Online ", "") for d in m["description"]]
    return out.dropna(how="all")
