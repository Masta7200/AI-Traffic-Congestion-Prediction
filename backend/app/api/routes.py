from fastapi import APIRouter, Depends, HTTPException

from app.schemas.traffic import (
    DailyPoint,
    ForecastInfo,
    ForecastRequest,
    ForecastResponse,
    HealthResponse,
    HourlyPoint,
    ModelInfo,
    PredictionRequest,
    PredictionResponse,
    SummaryResponse,
)
from app.services.analytics_service import (
    AnalyticsService,
    DatasetNotLoadedError,
    get_analytics_service,
)
from app.services.forecast_service import (
    ForecastNotAvailableError,
    ForecastService,
    InvalidForecastPointError,
    get_forecast_service,
)
from app.services.prediction_service import (
    ModelNotLoadedError,
    PredictionService,
    get_prediction_service,
)

router = APIRouter()


@router.get("/health", response_model=HealthResponse, tags=["system"])
def health(
    predictor: PredictionService = Depends(get_prediction_service),
    analytics: AnalyticsService = Depends(get_analytics_service),
    forecaster: ForecastService = Depends(get_forecast_service),
):
    return HealthResponse(
        status="ok",
        model_loaded=predictor.is_loaded,
        dataset_loaded=analytics.is_loaded,
        forecast_loaded=forecaster.is_loaded,
    )


@router.get("/model/info", response_model=ModelInfo, tags=["model"])
def model_info(predictor: PredictionService = Depends(get_prediction_service)):
    return predictor.info()


@router.post("/predict", response_model=PredictionResponse, tags=["model"])
def predict(
    payload: PredictionRequest,
    predictor: PredictionService = Depends(get_prediction_service),
):
    try:
        return predictor.predict(payload)
    except ModelNotLoadedError as exc:
        raise HTTPException(status_code=503, detail=str(exc)) from exc


def _analytics(fn):
    try:
        return fn()
    except DatasetNotLoadedError as exc:
        raise HTTPException(status_code=503, detail=str(exc)) from exc


@router.get("/analytics/summary", response_model=SummaryResponse, tags=["analytics"])
def analytics_summary(analytics: AnalyticsService = Depends(get_analytics_service)):
    return _analytics(analytics.summary)


@router.get("/analytics/hourly", response_model=list[HourlyPoint], tags=["analytics"])
def analytics_hourly(analytics: AnalyticsService = Depends(get_analytics_service)):
    return _analytics(analytics.hourly)


@router.get("/analytics/daily", response_model=list[DailyPoint], tags=["analytics"])
def analytics_daily(analytics: AnalyticsService = Depends(get_analytics_service)):
    return _analytics(analytics.daily)


@router.get("/forecast/info", response_model=ForecastInfo, tags=["forecast"])
def forecast_info(forecaster: ForecastService = Depends(get_forecast_service)):
    """Available days, horizons and held-out test metrics vs. baselines."""
    return forecaster.info()


@router.post("/forecast", response_model=ForecastResponse, tags=["forecast"])
def forecast(
    payload: ForecastRequest,
    forecaster: ForecastService = Depends(get_forecast_service),
):
    """Forecast the situation 15/30/60 min after the chosen moment, with the actual outcome."""
    try:
        return forecaster.forecast(payload)
    except ForecastNotAvailableError as exc:
        raise HTTPException(status_code=503, detail=str(exc)) from exc
    except InvalidForecastPointError as exc:
        raise HTTPException(status_code=422, detail=str(exc)) from exc
