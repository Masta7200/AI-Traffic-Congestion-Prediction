import { useEffect, useState } from "react";
import { trafficApi } from "../api/trafficApi";
import ForecastPanel from "../components/ForecastPanel";
import ModelComparison from "../components/ModelComparison";
import PredictionForm from "../components/PredictionForm";
import PredictionResult from "../components/PredictionResult";
import StatCard from "../components/StatCard";
import { DailyTrafficChart, HourlyTrafficChart } from "../components/TrafficChart";
import type {
  DailyPoint,
  HourlyPoint,
  PredictionRequest,
  PredictionResponse,
  SummaryResponse,
} from "../types/traffic";

export default function Dashboard() {
  const [summary, setSummary] = useState<SummaryResponse | null>(null);
  const [hourly, setHourly] = useState<HourlyPoint[]>([]);
  const [daily, setDaily] = useState<DailyPoint[]>([]);
  const [analyticsError, setAnalyticsError] = useState<string | null>(null);

  const [result, setResult] = useState<PredictionResponse | null>(null);
  const [predictError, setPredictError] = useState<string | null>(null);
  const [loading, setLoading] = useState(false);

  useEffect(() => {
    Promise.all([trafficApi.summary(), trafficApi.hourly(), trafficApi.daily()])
      .then(([s, h, d]) => {
        setSummary(s);
        setHourly(h);
        setDaily(d);
      })
      .catch((e: Error) => setAnalyticsError(e.message));
  }, []);

  const handlePredict = async (payload: PredictionRequest) => {
    setLoading(true);
    setPredictError(null);
    try {
      setResult(await trafficApi.predict(payload));
    } catch (e) {
      setResult(null);
      setPredictError((e as Error).message);
    } finally {
      setLoading(false);
    }
  };

  return (
    <div className="dashboard">
      <h2 className="section-title">1 · Forecasting (15 / 30 / 60 min ahead)</h2>
      <ForecastPanel />
      <ModelComparison />

      <h2 className="section-title">2 · Classify current conditions</h2>
      <p className="muted section-sub">
        Simpler model: given the vehicle counts right now, which situation is it? (99.8% accuracy because the label is
        largely determined by the current counts.)
      </p>
      <section className="grid grid--2">
        <PredictionForm onSubmit={handlePredict} loading={loading} />
        <PredictionResult result={result} error={predictError} />
      </section>

      <h2 className="section-title">3 · Dataset insights</h2>
      {analyticsError && <div className="card result--error">Analytics unavailable: {analyticsError}</div>}

      {summary && (
        <section className="grid grid--4">
          <StatCard label="Records" value={summary.total_records.toLocaleString()} hint="15-minute observations" />
          <StatCard label="Avg vehicles" value={summary.avg_total_vehicles} hint={`max ${summary.max_total_vehicles}`} />
          <StatCard label="Peak hour" value={`${summary.peak_hour}:00`} hint="highest average volume" />
          <StatCard
            label="Most common"
            value={summary.most_common_situation}
            hint={Object.entries(summary.situation_distribution)
              .map(([k, v]) => `${k}: ${v}`)
              .join(" · ")}
          />
        </section>
      )}

      {hourly.length > 0 && daily.length > 0 && (
        <section className="grid grid--2">
          <HourlyTrafficChart data={hourly} />
          <DailyTrafficChart data={daily} />
        </section>
      )}
    </div>
  );
}
