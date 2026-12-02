# Presentation Outline: AI Traffic Congestion Prediction

Use this as the skeleton for your slides and demo. The numbers come from the
notebook runs. If you retrain in Colab, update them from your own output.

## 1. Problem
- Urban congestion wastes time and fuel and increases pollution.
- Knowing the traffic *now* is easy: look at the road. The valuable question is
  **"what will traffic be like in 15, 30 or 60 minutes?"**, so drivers can
  leave earlier or later and planners can act before congestion builds.

## 2. Dataset
- Kaggle "Traffic Prediction Dataset": `TrafficTwoMonth.csv`.
- 5,952 readings = **62 consecutive days × 96 readings** (one every 15 min), no gaps.
- Columns: time, day of week, car / bike / bus / truck counts, total.
- Target: `Traffic Situation` (low 14% · normal 61% · high 6% · heavy 19%).
- Show: one-week time series coloured by situation, autocorrelation chart.

## 3. Step 1: a classifier (and why it isn't enough)
- Features: hour, weekday, rush-hour flag, vehicle counts, total, heavy-vehicle ratio.
- Gradient Boosting: **99.8% accuracy**.
- Why so high? The label is essentially a function of the current counts.
  The model *describes the present*; it doesn't predict anything.
- **This motivated the forecasting model.**

## 4. Step 2: forecasting 15 / 30 / 60 minutes ahead
- Reframed as a **time-series** problem: at time *t*, use only data up to *t*.
- 32 features:
  - **Recent history:** total 15 to 60 min ago, rolling 1 h / 4 h mean, trend (differences), volatility.
  - **Seasonality:** traffic *yesterday* and *last week* at the target time.
  - **Calendar:** hour (cyclical sin/cos), weekday, weekend, rush hour.
- One model per horizon. Compared Logistic Regression, Random Forest and
  Hist Gradient Boosting with **time-series cross-validation** (no shuffling).
- **Chronological split:** train on days 7–49, test on the **last 12 days**
  (purged boundary so no training target leaks into the test period).

## 5. Results: beating naive baselines
| Horizon | Model (Random Forest) | "Same as now" | "Same as yesterday" | Gain vs "same as now" |
|---|---|---|---|---|
| +15 min | **69.2%** | 63.5% | 57.8% | +5.7 pts |
| +30 min | **69.0%** | 59.5% | 57.8% | +9.5 pts |
| +60 min | **67.9%** | 53.7% | 57.8% | +14.3 pts |

- The model beats both baselines at every horizon, and **its lead grows the
  further ahead it forecasts**: naive guessing collapses, the model barely drops.
- Show: accuracy-vs-horizon chart, confusion matrices, permutation importance,
  "forecast vs actual" over two held-out days.
- Honest note: macro-F1 is ~0.54. The rare `high` class (6%) is hardest, and
  the labels are noisy (the situation flips between consecutive readings ~35% of the time).

## 6. System architecture
- Colab (training) → `forecast_models.joblib` + `traffic_model.joblib` →
  FastAPI (serving) → React dashboard.
- Feature code is shared: the forecasting notebook imports
  `backend/app/utils/forecasting.py`, so training and serving can't drift apart.
- See `docs/architecture.md`.

## 7. Live demo
1. Open the dashboard (`http://localhost:5173`) and show the status indicators.
2. **Forecast panel:** pick an *unseen* test day, 17:00 → see the last 3 hours,
   the +15/+30/+60 forecasts with confidence, then the revealed actual outcome.
3. Step through time with ◀ ▶ to watch the forecast update; point out a case
   where the model is right and "same as now" is wrong.
4. Show the **model vs baseline** chart.
5. Briefly show the simple classifier and explain why it's the "easy" model.
6. Show Swagger docs at `http://localhost:8000/docs`.

## 8. Limitations & future work
- Single location, two months → limited generalisation; noisy labels.
- The demo replays historical data; a real deployment would feed live sensor readings.
- Next: weather / holidays / events, gradient-boosted models with more tuning,
  deep sequence models (LSTM / Temporal CNN), forecasting vehicle counts directly.
- Deployment: Docker + cloud, scheduled retraining.

## 9. Conclusion
- End-to-end ML system: data → time-series features → validated models → API → UI.
- Moved from "describing the present" (99.8%, trivial) to **forecasting the future**,
  evaluated honestly against baselines.
