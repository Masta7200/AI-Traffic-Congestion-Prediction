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
