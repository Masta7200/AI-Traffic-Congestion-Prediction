# Deployment: API on Render, dashboard on Vercel

```
Browser ──> Vercel (React dashboard) ──HTTPS──> Render (FastAPI + models + dataset)
```

The repo already contains everything needed:
- `render.yaml`: Render Blueprint for the API (runs from the repo root so it can read `models/` and `data/`).
- `frontend/vercel.json`: Vite build settings for Vercel.
- `models/*.joblib` and `data/raw/TrafficTwoMonth.csv` are committed, so nothing has to be uploaded by hand.

Deploy the **API first**: the dashboard needs its URL.

## 1. API on Render
1. Sign in at https://render.com with GitHub.
2. **New → Blueprint** → select `AI-Traffic-Congestion-Prediction` → **Connect**.
3. Render reads `render.yaml` and asks for `CORS_ORIGINS`. Leave it empty for now (Vercel URLs are already allowed by `CORS_ORIGIN_REGEX`), then **Apply**.
4. Wait for the build (3–6 min). Status turns **Live**.
5. Copy the URL, e.g. `https://traffic-congestion-api.onrender.com`, and check:
   - `https://<your-api>.onrender.com/api/health` → `"forecast_loaded": true`
   - `https://<your-api>.onrender.com/docs` → Swagger

*Manual alternative (no Blueprint):* New → Web Service → this repo, Runtime **Python 3**, Root Directory **empty**,
Build `pip install -r backend/requirements.txt`,
Start `uvicorn app.main:app --app-dir backend --host 0.0.0.0 --port $PORT`,
Instance **Free**, env vars `PYTHON_VERSION=3.12.8` and `CORS_ORIGIN_REGEX=https://.*\.vercel\.app`.

## 2. Dashboard on Vercel
1. Sign in at https://vercel.com with GitHub.
2. **Add New → Project** → import `AI-Traffic-Congestion-Prediction`.
3. **Root Directory: `frontend`** (click Edit). Framework is detected as **Vite**.
4. **Environment Variables:** `VITE_API_URL` = your Render URL, **without** a trailing slash and **without** `/api`
   (e.g. `https://traffic-congestion-api.onrender.com`).
5. **Deploy**. You get a URL like `https://ai-traffic-congestion-prediction.vercel.app`.

`VITE_API_URL` is baked in at build time: if you change it, redeploy (Deployments → ⋯ → Redeploy).

## 3. Lock CORS to your site (optional)
In Render → your service → **Environment**, set `CORS_ORIGINS` to your Vercel URL.
`CORS_ORIGIN_REGEX` allows every `*.vercel.app` site; delete it if you only want your own URL.

## Updating
`git push` to `main` → Render and Vercel both redeploy automatically.
After retraining in Colab, commit the new `.joblib` files in `models/` and push.

## Things to know
- **Free Render instances sleep after 15 min without traffic.** The first request then takes ~1 minute
  (the navbar shows the API as offline until it wakes). Open `/api/health` a minute before a demo.
- The API uses ~110 MB RAM, well within the free 512 MB.
- Troubleshooting:
  - Dashboard says API offline / browser console shows a CORS error → check `VITE_API_URL` (no trailing `/`) and redeploy; check the Render URL is live.
  - Render build fails on scikit-learn → make sure `PYTHON_VERSION` is `3.12.8`.
  - `/api/health` shows `forecast_loaded: false` → `models/forecast_models.joblib` is not pushed.
