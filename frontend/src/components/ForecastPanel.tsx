import { useEffect, useState, type FormEvent } from "react";
import {
  CartesianGrid,
  ComposedChart,
  Legend,
  Line,
  ReferenceLine,
  ResponsiveContainer,
  Tooltip,
  XAxis,
  YAxis,
} from "recharts";
import { trafficApi } from "../api/trafficApi";
import type { ForecastInfo, ForecastResponse, HistoryPoint } from "../types/traffic";

const SITUATION_COLORS: Record<string, string> = {
  low: "#16a34a",
  normal: "#2563eb",
  high: "#f59e0b",
  heavy: "#dc2626",
};

const SLOTS = Array.from({ length: 96 }, (_, i) => {
  const h = Math.floor(i / 4);
  const m = (i % 4) * 15;
  return { h, m, label: `${String(h).padStart(2, "0")}:${String(m).padStart(2, "0")}` };
});

function SituationBadge({ value }: { value: string | null }) {
  if (!value) return <span className="badge badge--none">n/a</span>;
  return <span className={`badge badge--${value}`}>{value}</span>;
}

/** Recharts dot coloured by the traffic situation of that reading. */
function SituationDot(props: { cx?: number; cy?: number; payload?: HistoryPoint; value?: number | null }) {
  const { cx, cy, payload, value } = props;
  if (cx == null || cy == null || value == null || !payload) return null;
  return <circle cx={cx} cy={cy} r={4} fill={SITUATION_COLORS[payload.situation]} stroke="white" strokeWidth={1} />;
}

function ForecastChart({ data }: { data: ForecastResponse }) {
  const nowStep = data.history.find((p) => !p.is_future && p.time === data.time)?.step;
  const rows = data.history.map((p) => ({
    ...p,
    label: p.time,
    observed: !p.is_future ? p.total : null,
    // connect the "what happened next" line to the current point
    actual_next: p.is_future || p.step === nowStep ? p.total : null,
  }));

  return (
    <ResponsiveContainer width="100%" height={260}>
      <ComposedChart data={rows} margin={{ top: 8, right: 16, left: 0, bottom: 0 }}>
        <CartesianGrid strokeDasharray="3 3" stroke="var(--grid)" />
        <XAxis dataKey="label" interval={1} fontSize={12} />
        <YAxis fontSize={12} />
        <Tooltip
          formatter={(v: number, name: string) => [`${v} vehicles`, name]}
          labelFormatter={(l, payload) =>
            `${l} · ${payload?.[0]?.payload?.situation ?? ""}`
          }
        />
        <Legend />
        <ReferenceLine x={data.time} stroke="var(--muted)" strokeDasharray="4 4" label={{ value: "now", position: "top", fontSize: 12 }} />
        <Line dataKey="observed" name="Observed (known to the model)" stroke="#64748b" strokeWidth={2} dot={<SituationDot />} connectNulls={false} isAnimationActive={false} />
        <Line dataKey="actual_next" name="What actually happened next" stroke="#94a3b8" strokeWidth={2} strokeDasharray="6 4" dot={<SituationDot />} connectNulls={false} isAnimationActive={false} />
      </ComposedChart>
    </ResponsiveContainer>
  );
}

export default function ForecastPanel() {
  const [info, setInfo] = useState<ForecastInfo | null>(null);
  const [infoError, setInfoError] = useState<string | null>(null);
  const [dayIndex, setDayIndex] = useState<number | null>(null);
  const [slot, setSlot] = useState(17 * 4); // 17:00 - evening build-up
  const [result, setResult] = useState<ForecastResponse | null>(null);
  const [error, setError] = useState<string | null>(null);
  const [loading, setLoading] = useState(false);

  const run = async (day: number, slotIndex: number) => {
    setLoading(true);
    setError(null);
    try {
      const { h, m } = SLOTS[slotIndex];
      setResult(await trafficApi.forecast({ day_index: day, hour: h, minute: m }));
    } catch (e) {
      setResult(null);
      setError((e as Error).message);
    } finally {
      setLoading(false);
    }
  };

  useEffect(() => {
    trafficApi
      .forecastInfo()
      .then((i) => {
        setInfo(i);
        if (!i.loaded) return;
        const firstHeldOut = i.days.find((d) => d.is_held_out) ?? i.days[0];
        setDayIndex(firstHeldOut.day_index);
        void run(firstHeldOut.day_index, 17 * 4);
      })
      .catch((e: Error) => setInfoError(e.message));
    // eslint-disable-next-line react-hooks/exhaustive-deps
  }, []);

  const onSubmit = (e: FormEvent) => {
    e.preventDefault();
    if (dayIndex != null) void run(dayIndex, slot);
  };

  const shift = (delta: number) => {
    if (dayIndex == null || !info) return;
    let s = slot + delta;
    let d = dayIndex;
    if (s >= 96) { s -= 96; d += 1; }
    if (s < 0) { s += 96; d -= 1; }
    if (!info.days.some((x) => x.day_index === d)) return;
    setSlot(s);
    setDayIndex(d);
    void run(d, s);
  };

  if (infoError) return <div className="card result--error">Forecast unavailable: {infoError}</div>;
  if (!info) return <div className="card muted">Loading forecasting models…</div>;
  if (!info.loaded)
    return (
      <div className="card result--error">
        Forecasting models not loaded. Run <code>notebooks/traffic_forecast.ipynb</code> and copy{" "}
        <code>forecast_models.joblib</code> into <code>models/</code>.
      </div>
    );

  return (
    <div className="card forecast">
      <div className="forecast__header">
        <div>
          <h3 className="card__title">Forecast: what will traffic be in 15, 30 and 60 minutes?</h3>
          <p className="muted forecast__sub">
            Pick a moment in the dataset. The model only sees readings up to that moment (plus yesterday and last
            week) and forecasts ahead. Then we reveal what really happened.
          </p>
        </div>
        <form className="forecast__controls" onSubmit={onSubmit}>
          <label>
            Day
            <select value={dayIndex ?? ""} onChange={(e) => setDayIndex(Number(e.target.value))}>
              {info.days.map((d) => (
                <option key={d.day_index} value={d.day_index}>
                  Day {d.day_index} · {d.day_name.slice(0, 3)} {d.date}
                  {d.is_held_out ? " · unseen" : ""}
                </option>
              ))}
            </select>
          </label>
          <label>
            Time
            <select value={slot} onChange={(e) => setSlot(Number(e.target.value))}>
              {SLOTS.map((s, i) => (
                <option key={s.label} value={i}>{s.label}</option>
              ))}
            </select>
          </label>
          <div className="forecast__buttons">
            <button type="button" className="btn btn--ghost" onClick={() => shift(-1)} disabled={loading} title="15 min earlier">◀</button>
            <button className="btn" type="submit" disabled={loading}>{loading ? "…" : "Forecast"}</button>
            <button type="button" className="btn btn--ghost" onClick={() => shift(1)} disabled={loading} title="15 min later">▶</button>
          </div>
        </form>
      </div>

      {error && <p className="result--error">{error}</p>}

      {result && (
        <>
          <div className="forecast__now">
            <span>
              <strong>{result.day_name} {result.date}, {result.time}</strong> — now:{" "}
              <SituationBadge value={result.current_situation} /> ({result.current_total} vehicles / 15 min)
            </span>
            {result.is_held_out ? (
              <span className="tag tag--ok">Unseen test day: the model never trained on it</span>
            ) : (
              <span className="tag">Training-period day</span>
            )}
          </div>

          <div className="grid grid--3 forecast__cards">
            {result.forecasts.map((f) => (
              <div key={f.horizon_minutes} className={`horizon horizon--${f.predicted}`}>
                <div className="horizon__head">
                  <span className="horizon__h">+{f.horizon_minutes} min</span>
                  <span className="muted">{f.target_time}</span>
                </div>
                <div className="horizon__pred">
                  <SituationBadge value={f.predicted} />
                  <span className="muted">{(f.confidence * 100).toFixed(0)}% confident</span>
                </div>
                <div className="horizon__bars">
                  {["low", "normal", "high", "heavy"].map((c) => (
                    <div key={c} className="horizon__bar" title={`${c}: ${((f.probabilities[c] ?? 0) * 100).toFixed(1)}%`}>
                      <div style={{ height: `${(f.probabilities[c] ?? 0) * 100}%`, background: SITUATION_COLORS[c] }} />
                    </div>
                  ))}
                </div>
                <div className="horizon__actual">
                  Actual: <SituationBadge value={f.actual} />{" "}
                  {f.correct === true && <span className="ok">✓ correct</span>}
                  {f.correct === false && <span className="bad">✗ missed</span>}
                </div>
                <div className="muted horizon__baseline">
                  Naive guess ("same as now"): {f.persistence_baseline}
                  {f.actual && (f.persistence_baseline === f.actual ? " ✓" : " ✗")}
                </div>
              </div>
            ))}
          </div>

          <ForecastChart data={result} />
        </>
      )}
    </div>
  );
}
