# API Documentation

Base URL (local): `http://localhost:8000/api`
Interactive docs (Swagger): `http://localhost:8000/docs`

All responses are JSON. Errors use FastAPI's format: `{"detail": "..."}`.

| Method | Path | Description |
|---|---|---|
| GET | `/health` | API, model and dataset status |
| GET | `/model/info` | Loaded model name, metrics, features |
| POST | `/predict` | Predict the traffic situation |
| GET | `/analytics/summary` | Key dataset statistics |
| GET | `/analytics/hourly` | Average counts per hour |
| GET | `/analytics/daily` | Average volume & heavy-traffic share per weekday |

---

## GET /health
```json
{ "status": "ok", "model_loaded": true, "dataset_loaded": true }
```

## GET /model/info
```json
{
  "loaded": true,
  "model_name": "Random Forest",
  "classes": ["heavy", "high", "low", "normal"],
  "feature_columns": ["hour", "minute", "day_of_week", "..."],
  "metrics": { "accuracy": 0.99, "f1_macro": 0.98, "f1_weighted": 0.99, "cv_f1_macro": 0.98 },
  "trained_at": "2026-12-01T10:00:00+00:00",
  "sklearn_version": "1.6.1"
}
```
*(values are illustrative)*

## POST /predict

**Request body**

| Field | Type | Constraints |
|---|---|---|
| `hour` | int | 0–23 |
| `minute` | int | 0–59 (default 0) |
| `day_of_week` | string | `Monday` … `Sunday` |
| `car_count` | int | 0–1000 |
| `bike_count` | int | 0–1000 |
| `bus_count` | int | 0–1000 |
| `truck_count` | int | 0–1000 |

```json
{
  "hour": 8, "minute": 30, "day_of_week": "Monday",
  "car_count": 120, "bike_count": 20, "bus_count": 30, "truck_count": 25
}
```

**Response 200**
```json
{
  "traffic_situation": "heavy",
  "confidence": 0.93,
  "probabilities": { "heavy": 0.93, "high": 0.05, "low": 0.0, "normal": 0.02 },
  "total_vehicles": 195,
  "model_name": "Random Forest"
}
```

**Errors**
- `422` – invalid input (e.g. `hour: 25`, unknown day).
- `503` – model file not found in `models/`.

**curl**
```bash
curl -X POST http://localhost:8000/api/predict \
  -H "Content-Type: application/json" \
  -d '{"hour":8,"minute":30,"day_of_week":"Monday","car_count":120,"bike_count":20,"bus_count":30,"truck_count":25}'
```

## GET /analytics/summary
```json
{
  "total_records": 2976,
  "avg_total_vehicles": 114.2,
  "max_total_vehicles": 279,
  "peak_hour": 17,
  "most_common_situation": "normal",
  "vehicle_totals": { "car": 0, "bike": 0, "bus": 0, "truck": 0 },
  "situation_distribution": { "low": 0, "normal": 0, "high": 0, "heavy": 0 }
}
```
*(values are illustrative)*

## GET /analytics/hourly
```json
[ { "hour": 0, "avg_total": 80.1, "avg_car": 50.2, "avg_bike": 10.0, "avg_bus": 8.3, "avg_truck": 11.6 }, ... ]
```

## GET /analytics/daily
```json
[ { "day": "Monday", "avg_total": 112.4, "heavy_share": 0.18 }, ... ]
```
`heavy_share` is the fraction (0–1) of records labelled `heavy` on that day.

Analytics endpoints return `503` if `data/raw/TrafficTwoMonth.csv` is missing.

---

## Forecasting

The forecasting models need recent history (lags, yesterday, last week), so the
API **replays the dataset**: you choose a moment, it forecasts from the data
observed up to that moment, and it also returns what actually happened.
Days 0–6 can't be used because the first week is needed as history.

### GET /forecast/info
```json
{
  "loaded": true,
  "horizons": [15, 30, 60],
  "test_start_day": 50,
  "days": [ { "day_index": 7, "day_name": "Tuesday", "date": 17, "is_held_out": false }, "..." ],
  "metrics": [
    { "horizon_minutes": 15, "model_name": "Random Forest", "accuracy": 0.6916, "f1_macro": 0.542,
      "baseline_persistence_accuracy": 0.635, "baseline_yesterday_accuracy": 0.5775 },
    "..."
  ],
  "trained_at": "2026-12-01T14:17:00+00:00"
}
```
`is_held_out: true` marks the last 12 days, which the models never saw during training.

### POST /forecast

| Field | Type | Constraints |
|---|---|---|
| `day_index` | int | 7–61 |
| `hour` | int | 0–23 |
| `minute` | int | 0–59 (rounded down to the 15-min slot) |

```json
{ "day_index": 52, "hour": 17, "minute": 0 }
```

**Response 200** (shortened)
```json
{
  "day_index": 52, "day_name": "Tuesday", "date": 31, "time": "17:00",
  "is_held_out": true,
  "current_situation": "heavy", "current_total": 188,
  "history": [
    { "step": 5049, "time": "14:15", "total": 100, "car": 60, "bike": 19, "bus": 14, "truck": 7,
      "situation": "low", "is_future": false },
    "..."
  ],
  "forecasts": [
    { "horizon_minutes": 15, "target_time": "17:15", "predicted": "heavy", "confidence": 0.829,
      "probabilities": { "heavy": 0.829, "high": 0.1175, "low": 0.0045, "normal": 0.049 },
      "actual": "heavy", "correct": true, "persistence_baseline": "heavy", "model_name": "Random Forest" },
    "..."
  ]
}
```
- `history`: the last 3 hours (`is_future: false`) plus the next hour's real readings (`is_future: true`, which the model did **not** see).
- `actual` / `correct` are `null` when the target time is past the end of the dataset.
- `persistence_baseline`: the naive "same as now" guess, for comparison.

**Errors:** `422` invalid day/time (e.g. a day in the first week), `503` forecast models not in `models/`.

`GET /health` also returns `forecast_loaded`.
