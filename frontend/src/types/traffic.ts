// Mirrors backend/app/schemas/traffic.py

export type DayOfWeek =
  | "Monday"
  | "Tuesday"
  | "Wednesday"
  | "Thursday"
  | "Friday"
  | "Saturday"
  | "Sunday";

export const DAYS: DayOfWeek[] = [
  "Monday",
  "Tuesday",
  "Wednesday",
  "Thursday",
  "Friday",
  "Saturday",
  "Sunday",
];

export type TrafficSituation = "low" | "normal" | "high" | "heavy";

export interface PredictionRequest {
  hour: number;
  minute: number;
  day_of_week: DayOfWeek;
  car_count: number;
  bike_count: number;
  bus_count: number;
  truck_count: number;
}

export interface PredictionResponse {
  traffic_situation: TrafficSituation;
  confidence: number;
  probabilities: Record<string, number>;
  total_vehicles: number;
  model_name: string;
}

export interface HealthResponse {
  status: string;
  model_loaded: boolean;
  dataset_loaded: boolean;
  forecast_loaded: boolean;
}

export interface ModelInfo {
  loaded: boolean;
  model_name: string | null;
  classes: string[];
  feature_columns: string[];
  metrics: Record<string, number>;
  trained_at: string | null;
  sklearn_version: string | null;
}

export interface SummaryResponse {
  total_records: number;
  avg_total_vehicles: number;
  max_total_vehicles: number;
  peak_hour: number;
  most_common_situation: TrafficSituation;
  vehicle_totals: { car: number; bike: number; bus: number; truck: number };
  situation_distribution: Record<TrafficSituation, number>;
}

export interface HourlyPoint {
  hour: number;
  avg_total: number;
  avg_car: number;
  avg_bike: number;
  avg_bus: number;
  avg_truck: number;
}

export interface DailyPoint {
  day: DayOfWeek;
  avg_total: number;
  heavy_share: number;
}

// ---------------------------------------------------------------- forecasting

export interface ForecastDay {
  day_index: number;
  day_name: DayOfWeek;
  date: number;
  is_held_out: boolean;
}

export interface HorizonMetrics {
  horizon_minutes: number;
  model_name: string;
  accuracy: number;
  f1_macro: number;
  baseline_persistence_accuracy: number;
  baseline_yesterday_accuracy: number;
}

export interface ForecastInfo {
  loaded: boolean;
  horizons: number[];
  test_start_day: number | null;
  days: ForecastDay[];
  metrics: HorizonMetrics[];
  trained_at: string | null;
}

export interface ForecastRequest {
  day_index: number;
  hour: number;
  minute: number;
}

export interface HistoryPoint {
  step: number;
  time: string;
  total: number;
  car: number;
  bike: number;
  bus: number;
  truck: number;
  situation: TrafficSituation;
  is_future: boolean;
}

export interface HorizonForecast {
  horizon_minutes: number;
  target_time: string;
  predicted: TrafficSituation;
  confidence: number;
  probabilities: Record<string, number>;
  actual: TrafficSituation | null;
  correct: boolean | null;
  persistence_baseline: TrafficSituation;
  model_name: string;
}

export interface ForecastResponse {
  day_index: number;
  day_name: DayOfWeek;
  date: number;
  time: string;
  is_held_out: boolean;
  current_situation: TrafficSituation;
  current_total: number;
  history: HistoryPoint[];
  forecasts: HorizonForecast[];
}
