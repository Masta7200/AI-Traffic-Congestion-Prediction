import { useState, type FormEvent } from "react";
import { DAYS, type DayOfWeek, type PredictionRequest } from "../types/traffic";

interface Props {
  onSubmit: (payload: PredictionRequest) => void;
  loading: boolean;
}

const now = new Date();
const INITIAL: PredictionRequest = {
  hour: now.getHours(),
  minute: Math.floor(now.getMinutes() / 15) * 15, // dataset uses 15-min intervals
  day_of_week: DAYS[(now.getDay() + 6) % 7], // JS: 0 = Sunday
  car_count: 80,
  bike_count: 15,
  bus_count: 20,
  truck_count: 15,
};

const COUNT_FIELDS: { key: keyof PredictionRequest; label: string }[] = [
  { key: "car_count", label: "🚗 Cars" },
  { key: "bike_count", label: "🏍️ Bikes" },
  { key: "bus_count", label: "🚌 Buses" },
  { key: "truck_count", label: "🚚 Trucks" },
];

export default function PredictionForm({ onSubmit, loading }: Props) {
  const [form, setForm] = useState<PredictionRequest>(INITIAL);

  const setNumber = (key: keyof PredictionRequest, value: string) =>
    setForm((f) => ({ ...f, [key]: Math.max(0, Number(value) || 0) }));

  const handleSubmit = (e: FormEvent) => {
    e.preventDefault();
    onSubmit(form);
  };

  const total = form.car_count + form.bike_count + form.bus_count + form.truck_count;

  return (
    <form className="card form" onSubmit={handleSubmit}>
      <h3 className="card__title">Predict traffic situation</h3>

      <div className="form__row">
        <label>
          Day
          <select
            value={form.day_of_week}
            onChange={(e) => setForm({ ...form, day_of_week: e.target.value as DayOfWeek })}
          >
            {DAYS.map((d) => (
              <option key={d}>{d}</option>
            ))}
          </select>
        </label>
        <label>
          Hour
          <input type="number" min={0} max={23} value={form.hour}
            onChange={(e) => setForm({ ...form, hour: Math.min(23, Math.max(0, Number(e.target.value) || 0)) })} />
        </label>
        <label>
          Minute
          <select value={form.minute} onChange={(e) => setForm({ ...form, minute: Number(e.target.value) })}>
            {[0, 15, 30, 45].map((m) => (
              <option key={m} value={m}>{m.toString().padStart(2, "0")}</option>
            ))}
          </select>
        </label>
      </div>

      <div className="form__row">
        {COUNT_FIELDS.map(({ key, label }) => (
          <label key={key}>
            {label}
            <input type="number" min={0} max={1000} value={form[key] as number}
              onChange={(e) => setNumber(key, e.target.value)} />
          </label>
        ))}
      </div>

      <div className="form__footer">
        <span className="muted">Total vehicles: <strong>{total}</strong></span>
        <button className="btn" type="submit" disabled={loading}>
          {loading ? "Predicting…" : "Predict"}
        </button>
      </div>
    </form>
  );
}
