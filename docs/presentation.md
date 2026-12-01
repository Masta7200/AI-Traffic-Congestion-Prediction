# Presentation Outline — AI Traffic Congestion Prediction

Use this as the skeleton for your slides / demo. Fill in the numbers from your
notebook run.

## 1. Problem
- Urban congestion wastes time and fuel and increases pollution.
- Goal: predict the traffic situation (**low / normal / high / heavy**) from
  vehicle counts and time, so drivers and planners can react early.

## 2. Dataset
- Kaggle "Traffic Prediction Dataset" — `TrafficTwoMonth.csv` (5,952 rows, two months).
- 15-minute observations: time, day of week, car / bike / bus / truck counts, total.
- Target: `Traffic Situation` (4 classes).
- Show: class distribution plot, hourly volume plot.

## 3. Approach
- Feature engineering: hour, minute, weekday, weekend flag, rush-hour flag,
  counts, total, heavy-vehicle ratio.
- Models compared with 5-fold stratified CV (macro-F1):
  Logistic Regression, Random Forest, Gradient Boosting.
- Best model retrained on all data and exported with metadata.

## 4. Results
| Model | CV F1-macro |
|---|---|
| Logistic Regression | _fill in_ |
| Random Forest | _fill in_ |
| Gradient Boosting | _fill in_ |

- Test accuracy / F1 of the chosen model: _fill in_
- Confusion matrix + feature importance plots from the notebook.

## 5. System architecture
- Colab (training) → `traffic_model.joblib` → FastAPI (serving) → React dashboard.
- See `docs/architecture.md` for the diagram.

## 6. Live demo
1. Open the dashboard (`http://localhost:5173`) — show status indicators.
2. Walk through dataset insights: peak hour, hourly and weekday charts.
3. Predict a quiet scenario (Sunday 03:00, low counts) → **low**.
4. Predict a rush-hour scenario (Monday 08:30, high counts) → **high/heavy**.
5. Show Swagger docs at `http://localhost:8000/docs`.

## 7. Limitations & future work
- Single location, short time span → limited generalisation.
- Labels are strongly tied to vehicle totals; future work: forecast *future*
  congestion from past counts (time-series models such as LSTM / XGBoost with lags).
- Add weather, events, and holidays; deploy (Docker + cloud); live data feeds.

## 8. Conclusion
- End-to-end ML system: data → model → API → UI.
