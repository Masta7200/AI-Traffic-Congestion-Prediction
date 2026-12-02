# Architecture

## Overview

```
 ┌──────────────────────┐     traffic_model.joblib     ┌──────────────────────────┐
 │  Google Colab        │ ───────────────────────────▶ │  models/                 │
 │  notebooks/          │      (download & copy)       │                          │
 │  traffic_model.ipynb │                              └────────────┬─────────────┘
 └──────────┬───────────┘                                           │ joblib.load
            │ reads                                                 ▼
 ┌──────────▼───────────┐   read_csv   ┌───────────────────────────────────────────┐
 │ data/raw/TrafficTwoMonth.csv │ ───────────▶ │  FastAPI backend (backend/app)            │
 └──────────────────────┘              │  routes → services → utils/preprocessing  │
                                       └────────────────────┬──────────────────────┘
                                                            │ JSON over HTTP (/api/*)
                                       ┌────────────────────▼──────────────────────┐
                                       │  React + Vite frontend (frontend/src)     │
                                       │  Dashboard: form, result, stats, charts  │
                                       └───────────────────────────────────────────┘
```

## Components

### 1. Training (notebook, Google Colab)
- Loads `TrafficTwoMonth.csv` (5,952 rows), runs EDA, builds features, compares Logistic Regression,
  Random Forest and Gradient Boosting with 5-fold stratified CV (macro-F1).
- Retrains the best model on all data and saves a **bundle** with `joblib`:
  `model`, `model_name`, `feature_columns`, `classes`, `metrics`,
  `sklearn_version`, `trained_at`.

### 2. Backend (FastAPI)
| Layer | File | Responsibility |
|---|---|---|
| Entry point | `app/main.py` | App creation, CORS, startup loading |
| Config | `app/config.py` | Paths & settings from `backend/.env` |
| API | `app/api/routes.py` | HTTP endpoints, error → status codes |
| Schemas | `app/schemas/traffic.py` | Pydantic request/response validation |
| Services | `app/services/prediction_service.py` | Load model bundle, predict |
| | `app/services/analytics_service.py` | Dataset statistics for charts |
| Utils | `app/utils/preprocessing.py` | Feature engineering (shared with notebook) |

The model and dataset are loaded **once** at startup. If either file is missing
the API still starts; the affected endpoints return `503` with a clear message.

### 3. Frontend (React + TypeScript + Vite)
- `api/trafficApi.ts` – typed fetch client.
- `pages/Dashboard.tsx` – orchestrates data loading and prediction state.
- `components/` – `Navbar` (API/model status), `PredictionForm`, `PredictionResult`
  (class + probability bars), `StatCard`, `TrafficChart` (Recharts).
- In development Vite proxies `/api` to `http://localhost:8000`.

## Features used by the model

| Feature | Source |
|---|---|
| `hour`, `minute` | parsed from `Time` (`"12:00:00 AM"` format) |
| `day_of_week` | `Day of the week` → 0 (Mon) … 6 (Sun) |
| `is_weekend` | day_of_week ≥ 5 |
| `is_rush_hour` | hour in 7–9 or 16–19 |
| `CarCount`, `BikeCount`, `BusCount`, `TruckCount` | raw counts |
| `Total` | sum of counts (recomputed, not trusted from input) |
| `heavy_vehicle_ratio` | (Bus + Truck) / Total |

Target: `Traffic Situation` ∈ {low, normal, high, heavy}.

## Training/serving consistency
The notebook's feature cell is a copy of `backend/app/utils/preprocessing.py`.
Changing one without the other (and retraining) breaks predictions. The bundle
stores `feature_columns` and `sklearn_version`; the API logs a warning if the
installed scikit-learn version differs from the one used for training.

## Forecasting (15 / 30 / 60 minutes ahead)

```
TrafficTwoMonth.csv ──▶ prepare_series ──▶ build_forecast_features ──▶ 3 models (one per horizon)
   (62 days × 96 steps)      (step, day_index)    (lags, trends, yesterday / last week)
```

| Item | Where |
|---|---|
| Feature code (single source of truth) | `backend/app/utils/forecasting.py` |
| Training notebook (clones the repo and **imports** the module above) | `notebooks/traffic_forecast.ipynb` |
| Exported bundle | `models/forecast_models.joblib`: `models` {15, 30, 60}, `model_names`, `feature_columns`, `metrics`, `test_start_day`, `sklearn_version` |
| Serving | `backend/app/services/forecast_service.py` → `GET /api/forecast/info`, `POST /api/forecast` |
| UI | `frontend/src/components/ForecastPanel.tsx`, `ModelComparison.tsx` |

**No look-ahead:** every feature at step *t* uses data from *t* or earlier.
The target is the situation at *t + horizon*.

**Evaluation:** time-series CV on the training period for model selection, then a
chronological hold-out (days 50–61). The last 4 steps before the test period are purged
from training so no training target falls inside it. Results are compared with two
naive baselines: *persistence* (same as now) and *seasonal* (same as yesterday).

**Why the exported models are trained on days 7–49 only:** the held-out days stay
genuinely unseen, so the dashboard demo on those days shows real out-of-sample
forecasts next to what actually happened.

**Replay design:** a forecast needs history, so the API forecasts from a chosen moment
in the dataset. In production the same service would read the latest live sensor
readings instead.
