import {
  Bar,
  BarChart,
  CartesianGrid,
  Legend,
  Line,
  LineChart,
  ResponsiveContainer,
  Tooltip,
  XAxis,
  YAxis,
} from "recharts";
import type { DailyPoint, HourlyPoint } from "../types/traffic";

const COLORS = {
  car: "#2563eb",
  bike: "#16a34a",
  bus: "#f59e0b",
  truck: "#dc2626",
  total: "#7c3aed",
};

export function HourlyTrafficChart({ data }: { data: HourlyPoint[] }) {
  return (
    <div className="card">
      <h3 className="card__title">Average vehicles by hour</h3>
      <ResponsiveContainer width="100%" height={300}>
        <LineChart data={data} margin={{ top: 8, right: 16, left: 0, bottom: 0 }}>
          <CartesianGrid strokeDasharray="3 3" stroke="var(--grid)" />
          <XAxis dataKey="hour" tickFormatter={(h) => `${h}h`} />
          <YAxis />
          <Tooltip labelFormatter={(h) => `${h}:00`} />
          <Legend />
          <Line type="monotone" dataKey="avg_total" name="Total" stroke={COLORS.total} strokeWidth={3} dot={false} />
          <Line type="monotone" dataKey="avg_car" name="Cars" stroke={COLORS.car} dot={false} />
          <Line type="monotone" dataKey="avg_bike" name="Bikes" stroke={COLORS.bike} dot={false} />
          <Line type="monotone" dataKey="avg_bus" name="Buses" stroke={COLORS.bus} dot={false} />
          <Line type="monotone" dataKey="avg_truck" name="Trucks" stroke={COLORS.truck} dot={false} />
        </LineChart>
      </ResponsiveContainer>
    </div>
  );
}

export function DailyTrafficChart({ data }: { data: DailyPoint[] }) {
  const rows = data.map((d) => ({
    ...d,
    day: d.day.slice(0, 3),
    heavy_pct: Math.round(d.heavy_share * 100),
  }));
  return (
    <div className="card">
      <h3 className="card__title">Traffic by day of week</h3>
      <ResponsiveContainer width="100%" height={300}>
        <BarChart data={rows} margin={{ top: 8, right: 16, left: 0, bottom: 0 }}>
          <CartesianGrid strokeDasharray="3 3" stroke="var(--grid)" />
          <XAxis dataKey="day" />
          <YAxis yAxisId="left" />
          <YAxis yAxisId="right" orientation="right" unit="%" />
          <Tooltip />
          <Legend />
          <Bar yAxisId="left" dataKey="avg_total" name="Avg vehicles" fill={COLORS.car} radius={[4, 4, 0, 0]} />
          <Bar yAxisId="right" dataKey="heavy_pct" name="Heavy traffic %" fill={COLORS.truck} radius={[4, 4, 0, 0]} />
        </BarChart>
      </ResponsiveContainer>
    </div>
  );
}
