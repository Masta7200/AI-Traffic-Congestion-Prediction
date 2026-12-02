"""Request / response models for the API."""

from typing import Literal

from pydantic import BaseModel, Field

DayOfWeek = Literal[
    "Monday", "Tuesday", "Wednesday", "Thursday", "Friday", "Saturday", "Sunday"
]


class PredictionRequest(BaseModel):
    hour: int = Field(..., ge=0, le=23, examples=[8])
    minute: int = Field(0, ge=0, le=59, examples=[30])
    day_of_week: DayOfWeek = Field(..., examples=["Monday"])
    car_count: int = Field(..., ge=0, le=1000, examples=[120])
    bike_count: int = Field(..., ge=0, le=1000, examples=[20])
    bus_count: int = Field(..., ge=0, le=1000, examples=[30])
    truck_count: int = Field(..., ge=0, le=1000, examples=[25])


class PredictionResponse(BaseModel):
    traffic_situation: str
    confidence: float
    probabilities: dict[str, float]
    total_vehicles: int
    model_name: str


class ModelInfo(BaseModel):
    loaded: bool
    model_name: str | None = None
    classes: list[str] = []
    feature_columns: list[str] = []
    metrics: dict[str, float] = {}
    trained_at: str | None = None
    sklearn_version: str | None = None


class HealthResponse(BaseModel):
    status: str
    model_loaded: bool
    dataset_loaded: bool
    forecast_loaded: bool = False


class VehicleTotals(BaseModel):
    car: int
    bike: int
    bus: int
    truck: int


class SummaryResponse(BaseModel):
    total_records: int
    avg_total_vehicles: float
    max_total_vehicles: int
    peak_hour: int
    most_common_situation: str
    vehicle_totals: VehicleTotals
    situation_distribution: dict[str, int]


class HourlyPoint(BaseModel):
    hour: int
    avg_total: float
    avg_car: float
    avg_bike: float
    avg_bus: float
    avg_truck: float


class DailyPoint(BaseModel):
    day: str
    avg_total: float
    heavy_share: float


# ---------------------------------------------------------------- forecasting


class ForecastRequest(BaseModel):
    day_index: int = Field(..., ge=0, examples=[52], description="Day number in the dataset (0 = first day)")
    hour: int = Field(..., ge=0, le=23, examples=[17])
    minute: int = Field(0, ge=0, le=59, examples=[0], description="Rounded down to the 15-min slot")


class ForecastDay(BaseModel):
    day_index: int
    day_name: str
    date: int
    is_held_out: bool


class HorizonMetrics(BaseModel):
    horizon_minutes: int
    model_name: str
    accuracy: float
    f1_macro: float
    baseline_persistence_accuracy: float
    baseline_yesterday_accuracy: float


class ForecastInfo(BaseModel):
    loaded: bool
    horizons: list[int] = []
    test_start_day: int | None = None
    days: list[ForecastDay] = []
    metrics: list[HorizonMetrics] = []
    trained_at: str | None = None


class HistoryPoint(BaseModel):
    step: int
    time: str
    total: int
    car: int
    bike: int
    bus: int
    truck: int
    situation: str
    is_future: bool


class HorizonForecast(BaseModel):
    horizon_minutes: int
    target_time: str
    predicted: str
    confidence: float
    probabilities: dict[str, float]
    actual: str | None
    correct: bool | None
    persistence_baseline: str
    model_name: str


class ForecastResponse(BaseModel):
    day_index: int
    day_name: str
    date: int
    time: str
    is_held_out: bool
    current_situation: str
    current_total: int
    history: list[HistoryPoint]
    forecasts: list[HorizonForecast]
