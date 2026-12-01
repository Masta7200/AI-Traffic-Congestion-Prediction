import { useEffect, useState } from "react";
import { trafficApi } from "./api/trafficApi";
import Navbar from "./components/Navbar";
import Dashboard from "./pages/Dashboard";
import type { HealthResponse } from "./types/traffic";

export default function App() {
  const [health, setHealth] = useState<HealthResponse | null>(null);
  const [apiDown, setApiDown] = useState(false);

  useEffect(() => {
    trafficApi
      .health()
      .then(setHealth)
      .catch(() => setApiDown(true));
  }, []);

  return (
    <>
      <Navbar health={health} apiDown={apiDown} />
      <main className="container">
        <Dashboard />
      </main>
    </>
  );
}
