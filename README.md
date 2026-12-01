# 🚦 AI Traffic Congestion Prediction

Predicts the traffic situation — **low, normal, high or heavy** — from the time of day, the day of the week and vehicle counts (cars, bikes, buses, trucks).

- **Model training:** Google Colab notebook (scikit-learn)
- **API:** FastAPI
- **UI:** React + TypeScript + Vite + Recharts
- **Dataset:** [Traffic Prediction Dataset (Kaggle)](https://www.kaggle.com/datasets/hasibullahaman/traffic-prediction-dataset)

## Project structure

```
├── data/raw/TrafficTwoMonth.csv  # dataset (download from Kaggle)
├── notebooks/traffic_model.ipynb # EDA + training (run in Colab)
├── models/                       # put traffic_model.joblib here
├── backend/app/                  # FastAPI app
├── frontend/src/                 # React dashboard
└── docs/                         # architecture, API docs, presentation outline
```

## Workflow

### 1. Train the model (Google Colab)
1. Upload `notebooks/traffic_model.ipynb` to Colab (File → Upload notebook).
2. Upload `TrafficTwoMonth.csv` to Colab (or change `DATA_PATH` in the notebook).
3. Run all cells. Note the **scikit-learn version** printed in the first cell.
4. The last cell downloads `traffic_model.joblib` — move it into `models/`.

### 2. Add the dataset locally
Download `TrafficTwoMonth.csv` from Kaggle and place it in `data/raw/` (used by the dashboard's analytics).

### 3. Run the API
```bash
cd backend
python -m venv .venv
.venv\Scripts\activate            # Windows  (macOS/Linux: source .venv/bin/activate)
pip install -r requirements.txt
(scikit-learn is pinned to 1.6.1, the version used in Colab)
copy .env.example .env            # optional (macOS/Linux: cp)
uvicorn app.main:app --reload
```
API: http://localhost:8000 — Swagger docs: http://localhost:8000/docs

### 4. Run the UI
```bash
cd frontend
npm install
npm run dev
```
Open http://localhost:5173. The navbar shows whether the API, model and dataset are loaded.

## API endpoints
| Method | Path | Description |
|---|---|---|
| GET | `/api/health` | Status |
| GET | `/api/model/info` | Model metadata & metrics |
| POST | `/api/predict` | Predict traffic situation |
| GET | `/api/analytics/summary` | Dataset statistics |
| GET | `/api/analytics/hourly` | Hourly averages |
| GET | `/api/analytics/daily` | Weekday averages |

Full details: [docs/api_documentation.md](docs/api_documentation.md).

## Important
The feature engineering in the notebook must stay identical to
`backend/app/utils/preprocessing.py`. If you change features, update both and retrain.
