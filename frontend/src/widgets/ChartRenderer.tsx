import {
  Bar,
  BarChart,
  CartesianGrid,
  Cell,
  Line,
  LineChart,
  Pie,
  PieChart,
  ResponsiveContainer,
  Tooltip,
  XAxis,
  YAxis
} from "recharts";

import type { ChartModel } from "../types";
import { DataPreviewTable } from "../components/DataPreviewTable";

const palette = ["#0d5c63", "#2c7da0", "#81b29a", "#f2cc8f", "#d77a61", "#8d99ae"];

export function ChartRenderer({ chart }: { chart: ChartModel }) {
  const data = Array.isArray(chart.data_json) ? chart.data_json : [chart.data_json];

  if (chart.chart_type === "table") {
    return (
      <section className="panel chart-panel">
        <h3>{chart.title}</h3>
        <DataPreviewTable rows={data} />
      </section>
    );
  }

  if (chart.chart_type === "kpi") {
    return (
      <section className="panel chart-panel">
        <h3>{chart.title}</h3>
        <div className="kpi-grid">
          {data.map((item, index) => (
            <div className="kpi-card" key={index}>
              <span>{String(item.label ?? `Metric ${index + 1}`)}</span>
              <strong>{String(item.value ?? "-")}</strong>
            </div>
          ))}
        </div>
      </section>
    );
  }

  const xKey = String(chart.config_json.xKey ?? chart.config_json.nameKey ?? "name");
  const valueKey = String(chart.config_json.valueKey ?? "value");

  return (
    <section className="panel chart-panel">
      <h3>{chart.title}</h3>
      <div className="chart-box">
        <ResponsiveContainer width="100%" height={320}>
          {chart.chart_type === "line" ? (
            <LineChart data={data}>
              <CartesianGrid strokeDasharray="3 3" />
              <XAxis dataKey={xKey} />
              <YAxis />
              <Tooltip />
              <Line type="monotone" dataKey="indicator_value" stroke="#0d5c63" strokeWidth={3} />
              {chart.config_json.series?.toString().includes("change") ? (
                <Line type="monotone" dataKey="change" stroke="#d77a61" strokeWidth={2} />
              ) : null}
            </LineChart>
          ) : chart.chart_type === "pie" ? (
            <PieChart>
              <Tooltip />
              <Pie data={data} dataKey={valueKey} nameKey={xKey} outerRadius={110}>
                {data.map((_, index) => (
                  <Cell key={index} fill={palette[index % palette.length]} />
                ))}
              </Pie>
            </PieChart>
          ) : (
            <BarChart data={data}>
              <CartesianGrid strokeDasharray="3 3" />
              <XAxis dataKey={xKey} />
              <YAxis />
              <Tooltip />
              <Bar dataKey={valueKey} fill="#2c7da0" radius={[6, 6, 0, 0]} />
            </BarChart>
          )}
        </ResponsiveContainer>
      </div>
    </section>
  );
}
