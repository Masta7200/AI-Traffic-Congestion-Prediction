import type { PredictionResponse } from "../types/traffic";

const ORDER = ["low", "normal", "high", "heavy"];

const LABELS: Record<string, { emoji: string; text: string }> = {
  low: { emoji: "🟢", text: "Low traffic — roads are clear" },
  normal: { emoji: "🔵", text: "Normal traffic — usual flow" },
  high: { emoji: "🟠", text: "High traffic — expect slowdowns" },
  heavy: { emoji: "🔴", text: "Heavy traffic — congestion likely" },
};

interface Props {
  result: PredictionResponse | null;
  error: string | null;
}

export default function PredictionResult({ result, error }: Props) {
  if (error) {
    return (
      <div className="card result result--error">
        <h3 className="card__title">Prediction failed</h3>
        <p>{error}</p>
      </div>
    );
  }

  if (!result) {
    return (
      <div className="card result result--empty">
        <h3 className="card__title">Result</h3>
        <p className="muted">Fill in the form and click <strong>Predict</strong>.</p>
      </div>
    );
  }

  const label = LABELS[result.traffic_situation] ?? { emoji: "⚪", text: result.traffic_situation };
  const probs = ORDER.filter((c) => c in result.probabilities);

  return (
    <div className={`card result result--${result.traffic_situation}`}>
      <h3 className="card__title">Result</h3>
      <div className="result__main">
        <span className="result__emoji">{label.emoji}</span>
        <div>
          <div className="result__class">{result.traffic_situation.toUpperCase()}</div>
          <div className="muted">{label.text}</div>
        </div>
      </div>
      <p className="muted">
        Confidence <strong>{(result.confidence * 100).toFixed(1)}%</strong> · {result.total_vehicles} vehicles ·{" "}
        {result.model_name}
      </p>
      <div className="probs">
        {probs.map((c) => (
          <div key={c} className="probs__row">
            <span className="probs__label">{c}</span>
            <div className="probs__bar">
              <div className={`probs__fill probs__fill--${c}`} style={{ width: `${result.probabilities[c] * 100}%` }} />
            </div>
            <span className="probs__value">{(result.probabilities[c] * 100).toFixed(1)}%</span>
          </div>
        ))}
      </div>
    </div>
  );
}
