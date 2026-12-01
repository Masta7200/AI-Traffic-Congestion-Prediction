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
