"""Descriptive statistics over the raw dataset for the dashboard."""

import logging
from functools import lru_cache

import pandas as pd

from app.config import get_settings
from app.schemas.traffic import DailyPoint, HourlyPoint, SummaryResponse, VehicleTotals
from app.utils.preprocessing import (
    CLASS_ORDER,
    DAYS,
    TARGET_COLUMN,
    build_features,
    load_raw_dataset,
)

logger = logging.getLogger(__name__)


class DatasetNotLoadedError(RuntimeError):
    pass


class AnalyticsService:
    def __init__(self) -> None:
        self.df: pd.DataFrame | None = None
        self.load()

    def load(self) -> None:
        path = get_settings().data_file
        if not path.exists():
            logger.warning("Dataset not found at %s - analytics will return 503.", path)
            return
        raw = load_raw_dataset(path)
        features = build_features(raw)
        features["situation"] = raw[TARGET_COLUMN].values
        features["day_name"] = raw["Day of the week"].str.strip().values
        self.df = features
        logger.info("Loaded dataset with %d rows from %s", len(features), path)

    @property
    def is_loaded(self) -> bool:
        return self.df is not None

    def _require(self) -> pd.DataFrame:
        if self.df is None:
            raise DatasetNotLoadedError(
                "Dataset not loaded. Put TrafficTwoMonth.csv in data/raw/."
            )
        return self.df

    def summary(self) -> SummaryResponse:
        df = self._require()
        counts = df["situation"].value_counts()
        distribution = {c: int(counts.get(c, 0)) for c in CLASS_ORDER}
        return SummaryResponse(
            total_records=len(df),
            avg_total_vehicles=round(float(df["Total"].mean()), 1),
            max_total_vehicles=int(df["Total"].max()),
            peak_hour=int(df.groupby("hour")["Total"].mean().idxmax()),
            most_common_situation=str(counts.idxmax()),
            vehicle_totals=VehicleTotals(
                car=int(df["CarCount"].sum()),
                bike=int(df["BikeCount"].sum()),
                bus=int(df["BusCount"].sum()),
                truck=int(df["TruckCount"].sum()),
            ),
            situation_distribution=distribution,
        )

    def hourly(self) -> list[HourlyPoint]:
        df = self._require()
        g = df.groupby("hour")[["Total", "CarCount", "BikeCount", "BusCount", "TruckCount"]].mean()
        return [
            HourlyPoint(
                hour=int(h),
                avg_total=round(float(r["Total"]), 1),
                avg_car=round(float(r["CarCount"]), 1),
                avg_bike=round(float(r["BikeCount"]), 1),
                avg_bus=round(float(r["BusCount"]), 1),
                avg_truck=round(float(r["TruckCount"]), 1),
            )
            for h, r in g.iterrows()
        ]

    def daily(self) -> list[DailyPoint]:
        df = self._require()
        points = []
        for day in DAYS:
            sub = df[df["day_name"] == day]
            if sub.empty:
                continue
            points.append(
                DailyPoint(
                    day=day,
                    avg_total=round(float(sub["Total"].mean()), 1),
                    heavy_share=round(float((sub["situation"] == "heavy").mean()), 3),
                )
            )
        return points


@lru_cache
def get_analytics_service() -> AnalyticsService:
    return AnalyticsService()
