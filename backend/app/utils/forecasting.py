"""Time-series features for FORECASTING the traffic situation 15/30/60 min ahead.

Single source of truth: the forecasting notebook (notebooks/traffic_forecast.ipynb)
clones the repo and imports this module, so training and serving always use
exactly the same features.

The dataset is a continuous series of 15-minute readings (96 per day, no gaps),
so row order == time order. Every feature at step t uses ONLY data from t or
earlier; the target is the situation at t + horizon.
"""

import numpy as np
import pandas as pd

from app.utils.preprocessing import (
    CLASS_ORDER,
    COUNT_COLUMNS,
    TARGET_COLUMN,
    build_features,
)

STEP_MINUTES = 15
STEPS_PER_DAY = 24 * 60 // STEP_MINUTES  # 96
HORIZONS = [15, 30, 60]  # minutes ahead
SITUATION_TO_CODE = {c: i for i, c in enumerate(CLASS_ORDER)}  # low=0 ... heavy=3

# Rows before this step lack the 1-week lag features and cannot be used.
FIRST_VALID_STEP = 7 * STEPS_PER_DAY


def horizon_steps(minutes: int) -> int:
    return minutes // STEP_MINUTES


FORECAST_FEATURE_COLUMNS = (
    # calendar
    ["hour", "minute", "day_of_week", "is_weekend", "is_rush_hour", "tod_sin", "tod_cos"]
    # current reading
    + COUNT_COLUMNS
    + ["Total", "situation_now"]
    # recent history
    + [f"total_lag_{k}" for k in (1, 2, 3, 4)]
    + ["situation_lag_1", "total_diff_1", "total_diff_4",
       "total_roll_mean_4", "total_roll_std_4", "total_roll_mean_16"]
    # seasonality: what happened yesterday / last week at the TARGET time
    + [f"total_yday_plus_{m}" for m in HORIZONS]
    + [f"situation_yday_plus_{m}" for m in HORIZONS]
    + [f"total_lweek_plus_{m}" for m in HORIZONS]
)


def prepare_series(raw: pd.DataFrame) -> pd.DataFrame:
    """Raw dataset (in file order) -> one row per 15-min step with base columns."""
    raw = raw.reset_index(drop=True)
    s = build_features(raw)
    s["step"] = np.arange(len(s))
    s["day_index"] = s["step"] // STEPS_PER_DAY
    s["date"] = raw["Date"].to_numpy()
    s["day_name"] = raw["Day of the week"].astype(str).str.strip().to_numpy()
    s["situation"] = raw[TARGET_COLUMN].astype(str).str.strip().str.lower().to_numpy()
    s["situation_code"] = s["situation"].map(SITUATION_TO_CODE)
    return s


def build_forecast_features(s: pd.DataFrame) -> pd.DataFrame:
    """Features at each step t, using only information available at time t."""
    f = pd.DataFrame(index=s.index)
    total = s["Total"].astype(float)
    sit = s["situation_code"].astype(float)

    for col in ["hour", "minute", "day_of_week", "is_weekend", "is_rush_hour"]:
        f[col] = s[col]
    time_of_day = (s["hour"] * 60 + s["minute"]) / (24 * 60)
    f["tod_sin"] = np.sin(2 * np.pi * time_of_day)
    f["tod_cos"] = np.cos(2 * np.pi * time_of_day)

    for col in COUNT_COLUMNS:
        f[col] = s[col]
    f["Total"] = total
    f["situation_now"] = sit

    for k in (1, 2, 3, 4):
        f[f"total_lag_{k}"] = total.shift(k)
    f["situation_lag_1"] = sit.shift(1)
    f["total_diff_1"] = total - total.shift(1)
    f["total_diff_4"] = total - total.shift(4)
    f["total_roll_mean_4"] = total.rolling(4).mean()
    f["total_roll_std_4"] = total.rolling(4).std()
    f["total_roll_mean_16"] = total.rolling(16).mean()

    for m in HORIZONS:
        h = horizon_steps(m)
        f[f"total_yday_plus_{m}"] = total.shift(STEPS_PER_DAY - h)
        f[f"situation_yday_plus_{m}"] = sit.shift(STEPS_PER_DAY - h)
        f[f"total_lweek_plus_{m}"] = total.shift(7 * STEPS_PER_DAY - h)

    return f[FORECAST_FEATURE_COLUMNS]


def build_targets(s: pd.DataFrame) -> pd.DataFrame:
    """target_<m> = situation label m minutes after step t (NaN past the end)."""
    return pd.DataFrame(
        {f"target_{m}": s["situation"].shift(-horizon_steps(m)) for m in HORIZONS},
        index=s.index,
    )
