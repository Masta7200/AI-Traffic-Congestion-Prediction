import type {
  DailyPoint,
  ForecastInfo,
  ForecastRequest,
  ForecastResponse,
  HealthResponse,
  HourlyPoint,
  ModelInfo,
  PredictionRequest,
  PredictionResponse,
  SummaryResponse,
} from "../types/traffic";

// Empty in dev (Vite proxies /api to FastAPI). Set VITE_API_URL for production,
// e.g. VITE_API_URL=https://my-api.example.com
// Tolerates a pasted URL with a trailing "/" or "/api" and surrounding spaces.
const API_ORIGIN = (import.meta.env.VITE_API_URL ?? "")
  .trim()
  .replace(/\/+$/, "")
  .replace(/\/api$/, "");
const BASE_URL = `${API_ORIGIN}/api`;

async function request<T>(path: string, init?: RequestInit): Promise<T> {
  const res = await fetch(`${BASE_URL}${path}`, {
    headers: { "Content-Type": "application/json" },
    ...init,
  });
  if (!res.ok) {
    let detail = `${res.status} ${res.statusText}`;
    try {
      const body = await res.json();
      if (typeof body.detail === "string") detail = body.detail;
      else if (body.detail) detail = JSON.stringify(body.detail);
    } catch {
      /* non-JSON error body */
    }
    throw new Error(detail);
  }
  return res.json() as Promise<T>;
}

export const trafficApi = {
  health: () => request<HealthResponse>("/health"),
  modelInfo: () => request<ModelInfo>("/model/info"),
  predict: (payload: PredictionRequest) =>
    request<PredictionResponse>("/predict", {
      method: "POST",
      body: JSON.stringify(payload),
    }),
  summary: () => request<SummaryResponse>("/analytics/summary"),
  hourly: () => request<HourlyPoint[]>("/analytics/hourly"),
  daily: () => request<DailyPoint[]>("/analytics/daily"),
  forecastInfo: () => request<ForecastInfo>("/forecast/info"),
  forecast: (payload: ForecastRequest) =>
    request<ForecastResponse>("/forecast", {
      method: "POST",
      body: JSON.stringify(payload),
    }),
};
