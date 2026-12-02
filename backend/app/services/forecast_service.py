"""Serves the 15/30/60-minute forecasting models exported by
notebooks/traffic_forecast.ipynb (models/forecast_models.joblib).

Forecasts need recent history (lags, yesterday, last week), so the service
replays the dataset: the user picks a day + time, the service builds features
from everything observed up to that moment and forecasts ahead. Because the
dataset also contains what really happened next, each forecast is returned
with the actual outcome for comparison.
"""

import logging
from functools import lru_cache

import joblib
import pandas as pd
import sklearn

from app.config import get_settings
from app.schemas.traffic import (
    ForecastDay,
    ForecastInfo,
    ForecastRequest,
    ForecastResponse,
    HistoryPoint,
    HorizonForecast,
    HorizonMetrics,
)
from app.utils.forecasting import (
    FIRST_VALID_STEP,
    STEP_MINUTES,
    STEPS_PER_DAY,
    build_forecast_features,
    horizon_steps,
    prepare_series,
)
from app.utils.preprocessing import load_raw_dataset

logger = logging.getLogger(__name__)

HISTORY_STEPS = 12  # 3 hours of context shown in the chart


class ForecastNotAvailableError(RuntimeError):
    pass


class InvalidForecastPointError(ValueError):
    pass


def _fmt_time(hour: int, minute: int) -> str:
    return f"{int(hour):02d}:{int(minute):02d}"


class ForecastService:
    def __init__(self) -> None:
        self.bundle: dict | None = None
        self.series: pd.DataFrame | None = None
        self.features: pd.DataFrame | None = None
        self.load()

    def load(self) -> None:
        settings = get_settings()
        if not settings.forecast_model_file.exists():
            logger.warning("Forecast models not found at %s - /forecast will return 503.",
                           settings.forecast_model_file)
            return
        if not settings.data_file.exists():
            logger.warning("Dataset not found at %s - forecasting disabled.", settings.data_file)
            return

        bundle = joblib.load(settings.forecast_model_file)
        trained_with = bundle.get("sklearn_version")
        if trained_with and trained_with != sklearn.__version__:
            logger.warning("Forecast models trained with scikit-learn %s but running %s.",
                           trained_with, sklearn.__version__)

        self.series = prepare_series(load_raw_dataset(settings.data_file))
        self.features = build_forecast_features(self.series)[bundle["feature_columns"]]
        self.bundle = bundle
        logger.info("Loaded forecast models for horizons %s", bundle["horizons"])

    @property
    def is_loaded(self) -> bool:
        return self.bundle is not None

    def _require(self) -> dict:
        if not self.bundle:
            raise ForecastNotAvailableError(
                "Forecasting not available. Run notebooks/traffic_forecast.ipynb and copy "
                "forecast_models.joblib into the models/ folder."
            )
        return self.bundle

    def info(self) -> ForecastInfo:
        if not self.bundle:
            return ForecastInfo(loaded=False)
        b, s = self.bundle, self.series
        first_day = FIRST_VALID_STEP // STEPS_PER_DAY
        days = (
            s[s.day_index >= first_day]
            .groupby("day_index")
            .first()[["day_name", "date"]]
            .reset_index()
        )
        return ForecastInfo(
            loaded=True,
            horizons=b["horizons"],
            test_start_day=b["test_start_day"],
            days=[
                ForecastDay(
                    day_index=int(r.day_index),
                    day_name=r.day_name,
                    date=int(r.date),
                    is_held_out=int(r.day_index) >= b["test_start_day"],
                )
                for r in days.itertuples()
            ],
            metrics=[
                HorizonMetrics(horizon_minutes=m, model_name=b["model_names"][m], **b["metrics"][m])
                for m in b["horizons"]
            ],
            trained_at=b.get("trained_at"),
        )

    def forecast(self, req: ForecastRequest) -> ForecastResponse:
        b = self._require()
        s, feats = self.series, self.features

        step = req.day_index * STEPS_PER_DAY + req.hour * (60 // STEP_MINUTES) + req.minute // STEP_MINUTES
        if step < FIRST_VALID_STEP or step >= len(s):
            first_day = FIRST_VALID_STEP // STEPS_PER_DAY
            last_day = (len(s) - 1) // STEPS_PER_DAY
            raise InvalidForecastPointError(
                f"day_index must be between {first_day} and {last_day} "
                "(the first week is needed as history)."
            )

        x = feats.iloc[[step]]
        now = s.iloc[step]
        current = str(now.situation)

        forecasts = []
        for m in b["horizons"]:
            model = b["models"][m]
            proba = model.predict_proba(x)[0]
            probs = {str(c): round(float(p), 4) for c, p in zip(model.classes_, proba)}
            predicted = max(probs, key=probs.get)

            target_step = step + horizon_steps(m)
            actual = str(s.situation.iloc[target_step]) if target_step < len(s) else None
            target_minutes = (int(now.hour) * 60 + int(now.minute) + m) % (24 * 60)

            forecasts.append(
                HorizonForecast(
                    horizon_minutes=m,
                    target_time=_fmt_time(target_minutes // 60, target_minutes % 60),
                    predicted=predicted,
                    confidence=probs[predicted],
                    probabilities=probs,
                    actual=actual,
                    correct=None if actual is None else predicted == actual,
                    persistence_baseline=current,
                    model_name=b["model_names"][m],
                )
            )

        last = step + horizon_steps(max(b["horizons"]))
        window = s.iloc[max(0, step - HISTORY_STEPS + 1): min(len(s), last + 1)]
        history = [
            HistoryPoint(
                step=int(r.step),
                time=_fmt_time(r.hour, r.minute),
                total=int(r.Total),
                car=int(r.CarCount),
                bike=int(r.BikeCount),
                bus=int(r.BusCount),
                truck=int(r.TruckCount),
                situation=str(r.situation),
                is_future=int(r.step) > step,
            )
            for r in window.itertuples()
        ]

        return ForecastResponse(
            day_index=req.day_index,
            day_name=str(now.day_name),
            date=int(now.date),
            time=_fmt_time(now.hour, now.minute),
            is_held_out=req.day_index >= b["test_start_day"],
            current_situation=current,
            current_total=int(now.Total),
            history=history,
            forecasts=forecasts,
        )


@lru_cache
def get_forecast_service() -> ForecastService:
    return ForecastService()
