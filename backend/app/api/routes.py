from fastapi import APIRouter, Depends, HTTPException

from app.schemas.traffic import (
    DailyPoint,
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
):
    return HealthResponse(
        status="ok",
        model_loaded=predictor.is_loaded,
        dataset_loaded=analytics.is_loaded,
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
