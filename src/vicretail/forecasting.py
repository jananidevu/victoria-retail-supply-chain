"""Forecasting models and rolling-origin evaluation."""
from __future__ import annotations

import warnings

import numpy as np
import pandas as pd
from statsmodels.tsa.holtwinters import ExponentialSmoothing
from statsmodels.tsa.statespace.sarimax import SARIMAX

warnings.filterwarnings("ignore")


def seasonal_naive(train: pd.Series, h: int = 12) -> pd.Series:
    """Benchmark: same month last year."""
    idx = pd.date_range(train.index[-1] + pd.offsets.MonthBegin(), periods=h, freq="MS")
    return pd.Series(train.iloc[-12:].values[:h], index=idx)


def holt_winters(train: pd.Series, h: int = 12) -> pd.Series:
    """Damped additive trend, multiplicative seasonality."""
    m = ExponentialSmoothing(train, trend="add", damped_trend=True, seasonal="mul",
                             seasonal_periods=12).fit(optimized=True)
    return m.forecast(h)


def sarima(train: pd.Series, h: int = 12) -> pd.Series:
    """Airline-style SARIMA(1,1,1)(0,1,1)12 on log turnover."""
    m = SARIMAX(np.log(train), order=(1, 1, 1), seasonal_order=(0, 1, 1, 12),
                enforce_stationarity=False, enforce_invertibility=False).fit(disp=False)
    return np.exp(m.forecast(h))


MODELS = {"Seasonal naive": seasonal_naive, "Holt-Winters": holt_winters, "SARIMA": sarima}


def rolling_origin(series: pd.Series, test_years: list[int], train_years: int = 8,
                   models: dict = MODELS) -> pd.DataFrame:
    """Forecast each financial year (Jul-Jun) in test_years from the data before it.

    Returns one row per (model, test year) with MAPE over the 12 months and the
    absolute % error on the November-December peak (what matters for staffing).
    """
    series = series.asfreq("MS")
    rows = []
    for fy in test_years:
        start = pd.Timestamp(f"{fy - 1}-07-01")
        test = series[start:start + pd.DateOffset(months=11)]
        train = series[start - pd.DateOffset(years=train_years):start - pd.DateOffset(months=1)]
        for name, fn in models.items():
            pred = fn(train, 12)
            pred.index = test.index
            ape = (pred - test).abs() / test
            peak = test.index.month.isin([11, 12])
            peak_err = abs(pred[peak].sum() - test[peak].sum()) / test[peak].sum()
            rows.append({"model": name, "test_fy": f"FY{str(fy)[2:]}", "MAPE": ape.mean(),
                         "peak_error": peak_err})
    return pd.DataFrame(rows)
