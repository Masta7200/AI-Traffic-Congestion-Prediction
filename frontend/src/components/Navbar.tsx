import type { HealthResponse } from "../types/traffic";

interface Props {
  health: HealthResponse | null;
  apiDown: boolean;
}

function StatusDot({ ok, label }: { ok: boolean | null; label: string }) {
  const cls = ok === null ? "dot dot--idle" : ok ? "dot dot--ok" : "dot dot--bad";
  return (
    <span className="status">
      <span className={cls} />
      {label}
    </span>
  );
}

export default function Navbar({ health, apiDown }: Props) {
  return (
    <header className="navbar">
      <div className="navbar__inner container">
        <div className="brand">
          <span className="brand__icon">🚦</span>
          <span>Traffic Congestion Prediction</span>
        </div>
        <div className="navbar__status">
          <StatusDot ok={apiDown ? false : health ? true : null} label="API" />
          <StatusDot ok={apiDown ? false : health?.forecast_loaded ?? null} label="Forecast" />
          <StatusDot ok={apiDown ? false : health?.model_loaded ?? null} label="Classifier" />
          <StatusDot ok={apiDown ? false : health?.dataset_loaded ?? null} label="Dataset" />
        </div>
      </div>
    </header>
  );
}
