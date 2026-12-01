"""Feature engineering shared by training (notebook) and inference (API).

The notebook contains an exact copy of `build_features`. If you change the
features here, change them in notebooks/traffic_model.ipynb too and retrain,
otherwise the API will feed the model columns it was not trained on.

Raw dataset columns (Kaggle "Traffic Prediction Dataset", TrafficTwoMonth.csv):
    Time, Date, Day of the week, CarCount, BikeCount, BusCount, TruckCount,
    Total, Traffic Situation
"""

from pathlib import Path

import pandas as pd

DAYS = ["Monday", "Tuesday", "Wednesday", "Thursday", "Friday", "Saturday", "Sunday"]
DAY_TO_INDEX = {day: i for i, day in enumerate(DAYS)}

CLASS_ORDER = ["low", "normal", "high", "heavy"]
TARGET_COLUMN = "Traffic Situation"

COUNT_COLUMNS = ["CarCount", "BikeCount", "BusCount", "TruckCount"]

FEATURE_COLUMNS = [
    "hour",
    "minute",
    "day_of_week",
    "is_weekend",
    "is_rush_hour",
    "CarCount",
    "BikeCount",
    "BusCount",
    "TruckCount",
    "Total",
    "heavy_vehicle_ratio",
]


def is_rush_hour(hour: int) -> int:
    """Morning (7-9h) and evening (16-19h) commuting peaks."""
    return int(7 <= hour <= 9 or 16 <= hour <= 19)


def build_features(df: pd.DataFrame) -> pd.DataFrame:
    """Turn raw rows (Time, Day of the week, counts) into model features."""
    out = pd.DataFrame(index=df.index)

    time = pd.to_datetime(df["Time"].astype(str).str.strip(), format="%I:%M:%S %p")
    out["hour"] = time.dt.hour
    out["minute"] = time.dt.minute

    out["day_of_week"] = df["Day of the week"].astype(str).str.strip().map(DAY_TO_INDEX)
    out["is_weekend"] = (out["day_of_week"] >= 5).astype(int)
    out["is_rush_hour"] = out["hour"].apply(is_rush_hour)

    for col in COUNT_COLUMNS:
        out[col] = df[col].astype(int)
    out["Total"] = out[COUNT_COLUMNS].sum(axis=1)
    out["heavy_vehicle_ratio"] = (out["BusCount"] + out["TruckCount"]) / out["Total"].clip(lower=1)

    return out[FEATURE_COLUMNS]


def load_raw_dataset(path: str | Path) -> pd.DataFrame:
    df = pd.read_csv(path)
    df.columns = [c.strip() for c in df.columns]
    if TARGET_COLUMN in df.columns:
        df[TARGET_COLUMN] = df[TARGET_COLUMN].astype(str).str.strip().str.lower()
    return df


def single_input_to_raw(
    hour: int,
    minute: int,
    day_of_week: str,
    car_count: int,
    bike_count: int,
    bus_count: int,
    truck_count: int,
) -> pd.DataFrame:
    """Build a one-row raw DataFrame in the dataset's format from API input."""
    time_str = pd.Timestamp(2000, 1, 1, hour, minute).strftime("%I:%M:%S %p")
    return pd.DataFrame(
        [
            {
                "Time": time_str,
                "Day of the week": day_of_week,
                "CarCount": car_count,
                "BikeCount": bike_count,
                "BusCount": bus_count,
                "TruckCount": truck_count,
            }
        ]
    )
