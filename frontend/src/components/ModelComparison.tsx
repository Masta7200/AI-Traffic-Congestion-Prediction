import { useEffect, useState } from "react";
import {
  Bar,
  BarChart,
  CartesianGrid,
  Legend,
  ResponsiveContainer,
  Tooltip,
  XAxis,
  YAxis,
} from "recharts";
import { trafficApi } from "../api/trafficApi";
import type { HorizonMetrics } from "../types/traffic";

const pct = (v: number) => `${(v * 100).toFixed(1)}%`;

/** Held-out test accuracy of the forecasting models vs. the naive baselines. */
export default function ModelComparison() {
  const [metrics, setMetrics] = useState<HorizonMetrics[]>([]);

  useEffect(() => {
    trafficApi
      .forecastInfo()
      .then((i) => setMetrics(i.metrics))
      .catch(() => setMetrics([]));
  }, []);

  if (metrics.length === 0) return null;

  const rows = metrics.map((m) => ({
    horizon: `+${m.horizon_minutes} min`,
    Model: Math.round(m.accuracy * 1000) / 10,
    "Same as now": Math.round(m.baseline_persistence_accuracy * 1000) / 10,
    "Same as yesterday": Math.round(m.baseline_yesterday_accuracy * 1000) / 10,
  }));

  return (
    <div className="grid grid--2">
      <div className="card">
        <h3 className="card__title">Does the model beat a naive guess? (unseen last 12 days)</h3>
        <ResponsiveContainer width="100%" height={260}>
          <BarChart data={rows} margin={{ top: 8, right: 16, left: 0, bottom: 0 }}>
            <CartesianGrid strokeDasharray="3 3" stroke="var(--grid)" />
            <XAxis dataKey="horizon" />
            <YAxis unit="%" domain={[0, 100]} />
            <Tooltip formatter={(v: number) => `${v}%`} />
            <Legend />
            <Bar dataKey="Model" fill="#7c3aed" radius={[4, 4, 0, 0]} />
            <Bar dataKey="Same as now" fill="#94a3b8" radius={[4, 4, 0, 0]} />
            <Bar dataKey="Same as yesterday" fill="#cbd5e1" radius={[4, 4, 0, 0]} />
          </BarChart>
        </ResponsiveContainer>
      </div>
      <div className="card">
        <h3 className="card__title">Test metrics by horizon</h3>
        <table className="table">
          <thead>
            <tr>
              <th>Horizon</th>
              <th>Model</th>
              <th>Accuracy</th>
              <th>F1 (macro)</th>
              <th>Gain vs "same as now"</th>
            </tr>
          </thead>
          <tbody>
            {metrics.map((m) => {
              const gain = m.accuracy - m.baseline_persistence_accuracy;
              return (
                <tr key={m.horizon_minutes}>
                  <td>+{m.horizon_minutes} min</td>
                  <td>{m.model_name}</td>
                  <td>{pct(m.accuracy)}</td>
                  <td>{m.f1_macro.toFixed(3)}</td>
                  <td className={gain >= 0 ? "ok" : "bad"}>
                    {gain >= 0 ? "+" : ""}
                    {(gain * 100).toFixed(1)} pts
                  </td>
                </tr>
              );
            })}
          </tbody>
        </table>
        <p className="muted table__note">
          Tested on the last 12 days, which were never used for training. Accuracy drops as the horizon grows, which
          is expected: the further ahead, the harder the forecast.
        </p>
      </div>
    </div>
  );
}
