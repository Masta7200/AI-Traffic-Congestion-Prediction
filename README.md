# 🚦 AI Traffic Congestion Prediction

Two models built on the same traffic data:

1. **Forecasting (main model):** given everything observed up to now, it predicts the traffic situation (**low, normal, high or heavy**) **15, 30 and 60 minutes ahead**. It uses lag, trend and seasonal features, a chronological train/test split, and comparisons against naive baselines.
2. **Classifier:** labels the *current* situation from the current vehicle counts (cars, bikes, buses, trucks), time and day.

- **Model training:** Google Colab notebooks (scikit-learn)
- **API:** FastAPI
- **UI:** React + TypeScript + Vite + Recharts
- **Dataset:** [Traffic Prediction Dataset (Kaggle)](https://www.kaggle.com/datasets/hasibullahaman/traffic-prediction-dataset), `TrafficTwoMonth.csv` (62 days × 96 readings of 15 min)

## Results (held-out last 12 days, never used for training)

| Horizon | Forecast model | Baseline "same as now" | Baseline "same as yesterday" |
|---|---|---|---|
| +15 min | **69.2%** | 63.5% | 57.8% |
| +30 min | **69.0%** | 59.5% | 57.8% |
| +60 min | **67.9%** | 53.7% | 57.8% |

The current-situation classifier reaches 99.8% accuracy, because the label is largely determined by the current counts. The forecasting task is the harder one.

## Project structure

```
├── data/raw/TrafficTwoMonth.csv     # dataset
├── notebooks/
│   ├── traffic_model.ipynb          # classifier: EDA + training
│   └── traffic_forecast.ipynb       # forecasting: time-series features, baselines, training
├── models/                          # traffic_model.joblib, forecast_models.joblib
├── backend/app/                     # FastAPI app
│   └── utils/forecasting.py         # forecasting features (imported by the notebook too)
├── frontend/src/                    # React dashboard
└── docs/                            # architecture, API docs, presentation outline
```

## Workflow

### 1. Train the models (Google Colab)
**Forecasting:** open `notebooks/traffic_forecast.ipynb` from GitHub in Colab (File → Open notebook → GitHub) and click **Runtime → Run all**.
It clones this repo itself, so the dataset and feature code come along automatically.
The last cell downloads `forecast_models.joblib`. Put it in `models/`.

**Classifier:** open `notebooks/traffic_model.ipynb`, upload `TrafficTwoMonth.csv`, and run all.
The last cell downloads `traffic_model.joblib`. Put it in `models/`.

Both notebooks print the scikit-learn version. The backend pins **1.6.1** to match Colab.

### 2. Run the API
```bash
cd backend
python -m venv .venv               # on Windows you may need: py -3.13 -m venv .venv
.venv\Scripts\activate             # macOS/Linux: source .venv/bin/activate
pip install -r requirements.txt
uvicorn app.main:app --reload
```
API: http://localhost:8000. Swagger docs: http://localhost:8000/docs

### 3. Run the UI
```bash
cd frontend
npm install
npm run dev
```
Open http://localhost:5173. The navbar shows whether the API, forecast models, classifier and dataset are loaded.

## Deployment
API on **Render**, dashboard on **Vercel**. Step-by-step guide: [docs/deployment.md](docs/deployment.md).

## API endpoints
| Method | Path | Description |
|---|---|---|
| GET | `/api/health` | Status |
| GET | `/api/forecast/info` | Available days, horizons, test metrics vs. baselines |
| POST | `/api/forecast` | Forecast +15/+30/+60 min from a chosen moment, with the actual outcome |
| GET | `/api/model/info` | Classifier metadata & metrics |
| POST | `/api/predict` | Classify the current traffic situation |
| GET | `/api/analytics/summary` | Dataset statistics |
| GET | `/api/analytics/hourly` | Hourly averages |
| GET | `/api/analytics/daily` | Weekday averages |

Full details: [docs/api_documentation.md](docs/api_documentation.md).

## Important
- Forecasting features live only in `backend/app/utils/forecasting.py`. The notebook imports this file, so after changing it, push and re-run the notebook.
- The classifier's feature cell in `traffic_model.ipynb` is a copy of `backend/app/utils/preprocessing.py`. Keep the two identical.
