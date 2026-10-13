import {
  LineChart,
  Line,
  XAxis,
  YAxis,
  Tooltip,
  Legend,
  ResponsiveContainer,
  CartesianGrid,
} from "recharts";

export function DataView({ view }: { view: any }) {
  if (!view) return null;
  return (
    <div>
      {view.notice && <p className="muted hint-line">{view.notice}</p>}
      {view.disclaimer && <p className="muted hint-line">{view.disclaimer}</p>}
      {view.title && <h3 style={{ marginTop: 0 }}>{view.title}</h3>}
      {view.subtitle && <p className="muted">{view.subtitle}</p>}

      {view.cards && (
        <div className="cards-grid" style={{ marginBottom: 16 }}>
          {view.cards.map((c: any) => (
            <div className="metric-card" key={c.label}>
              <div className="label">{c.label}</div>
              <div className="value">{formatValue(c.value)}</div>
            </div>
          ))}
        </div>
      )}

      {view.table && (
        <div className="table-wrap" style={{ marginBottom: 16 }}>
          <table className="data">
            <thead>
              <tr>
                {view.table.columns.map((col: any) => (
                  <th key={col.key}>{col.label}</th>
                ))}
              </tr>
            </thead>
            <tbody>
              {(view.table.rows || []).length === 0 ? (
                <tr>
                  <td colSpan={view.table.columns.length}>Нет данных</td>
                </tr>
              ) : (
                view.table.rows.map((row: any, idx: number) => (
                  <tr key={idx}>
                    {view.table.columns.map((col: any) => (
                      <td key={col.key}>{formatValue(row[col.key])}</td>
                    ))}
                  </tr>
                ))
              )}
            </tbody>
          </table>
        </div>
      )}

      {view.chart && view.chart.series?.length > 0 && (
        <div className="chart-box">
          <ResponsiveContainer width="100%" height="100%">
            <LineChart data={view.chart.series}>
              <CartesianGrid strokeDasharray="3 3" stroke="#e4e0d8" />
              <XAxis dataKey={view.chart.xKey} tick={{ fontSize: 12 }} />
              <YAxis tick={{ fontSize: 12 }} />
              <Tooltip />
              <Legend />
              {(view.chart.lines || []).map((line: any, i: number) => (
                <Line
                  key={line.key}
                  type="monotone"
                  dataKey={line.key}
                  name={line.label}
                  stroke={i === 0 ? "#ff0508" : "#33373b"}
                  strokeWidth={2}
                  dot={false}
                />
              ))}
            </LineChart>
          </ResponsiveContainer>
        </div>
      )}
    </div>
  );
}

function formatValue(v: unknown) {
  if (v === null || v === undefined || v === "") return "—";
  if (typeof v === "number") return new Intl.NumberFormat("ru-RU").format(v);
  if (typeof v === "boolean") return v ? "Да" : "Нет";
  if (typeof v === "object") return JSON.stringify(v);
  return String(v);
}
