"""Basic checks for the project's reusable code. Run with:  pytest -q"""
import sys
from pathlib import Path

import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))

from vicretail.abs_loader import load_state_industry  # noqa: E402
from vicretail.seasonality import seasonal_index, workload_index, november_share  # noqa: E402
from vicretail.workforce import DCAssumptions, black_friday, weekly_units, compare_strategies  # noqa: E402


def synthetic(peak=1.5):
    idx = pd.date_range("2015-01-01", "2024-12-01", freq="MS")
    pattern = np.where(idx.month == 12, peak, 1.0)
    return pd.Series(100 * (1.003 ** np.arange(len(idx))) * pattern, index=idx)


def test_seasonal_index_averages_one_and_finds_peak():
    si = seasonal_index(synthetic())
    assert abs(si.mean() - 1) < 1e-9
    assert si.idxmax() == "Dec" and si["Dec"] > 1.3


def test_workload_lead_zero_is_identity():
    si = seasonal_index(synthetic())
    assert np.allclose(workload_index(si, 0.0), si)


def test_black_friday_dates():
    assert black_friday(2025) == pd.Timestamp("2025-11-28")
    assert black_friday(2026) == pd.Timestamp("2026-11-27")
    assert black_friday(2027) == pd.Timestamp("2027-11-26")


def test_weekly_units_preserve_annual_volume():
    a = DCAssumptions(annual_units=1_000_000)
    flat = pd.Series([1.0] * 12)
    wk = weekly_units(flat, 2027, a)
    # full weeks borrow a few days either side of the year, so allow ~2%
    assert abs(wk.sum() / 1_000_000 - 1) < 0.02


def test_forecast_led_never_has_backlog():
    a = DCAssumptions()
    si = seasonal_index(synthetic())
    summary, _ = compare_strategies(weekly_units(workload_index(si), 2027, a), a)
    assert summary.loc["forecast-led", "Peak backlog (units)"] == 0


def test_abs_table11_victoria_loads():
    vic = load_state_industry(ROOT / "data/raw/8501011.xlsx", "Victoria")
    assert vic.shape[1] == 21 and vic.isna().sum().sum() == 0
    share = november_share(vic[["Total (Industry)"]])
    assert share.iloc[:, 0].between(0.3, 0.6).all()
