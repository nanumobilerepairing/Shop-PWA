import { Area, AreaChart, CartesianGrid, ResponsiveContainer, Tooltip, XAxis, YAxis } from "recharts";
import { formatCurrency } from "../../../utils/formatCurrency";
import "./RevenueChart.css";

export function RevenueChart({ data = [] }) {
  const chartData = data.map((d) => ({
    ...d,
    amountNum: Number(d.amount || 0),
    shortDate: d.date?.slice(5) || d.date,
  }));

  return (
    <div className="nanu-chart-card card">
      <div className="nanu-chart-card__header">
        <div>
          <h3 className="section-heading">Collection Trend</h3>
          <p className="nanu-chart-card__sub">Daily net receipts over the last 14 days</p>
        </div>
      </div>

      <div className="nanu-chart-card__body">
        {chartData.length === 0 ? (
          <div className="nanu-chart-card__empty">No collection data yet.</div>
        ) : (
          <ResponsiveContainer width="100%" height={240}>
            <AreaChart data={chartData} margin={{ top: 10, right: 12, left: 0, bottom: 0 }}>
              <defs>
                <linearGradient id="nanuGoldFill" x1="0" y1="0" x2="0" y2="1">
                  <stop offset="5%" stopColor="#F5B82E" stopOpacity={0.35} />
                  <stop offset="95%" stopColor="#F5B82E" stopOpacity={0.02} />
                </linearGradient>
              </defs>
              <CartesianGrid strokeDasharray="3 3" stroke="var(--color-border)" vertical={false} />
              <XAxis dataKey="shortDate" tick={{ fontSize: 12, fill: "var(--color-muted)" }} axisLine={false} tickLine={false} />
              <YAxis tick={{ fontSize: 12, fill: "var(--color-muted)" }} axisLine={false} tickLine={false} width={54} />
              <Tooltip
                formatter={(val) => [formatCurrency(val), "Collections"]}
                contentStyle={{
                  background: "var(--color-surface)",
                  border: "1px solid var(--color-border)",
                  borderRadius: "12px",
                  fontSize: "0.85rem",
                }}
              />
              <Area
                type="monotone"
                dataKey="amountNum"
                stroke="#D97706"
                strokeWidth={2.5}
                fillOpacity={1}
                fill="url(#nanuGoldFill)"
              />
            </AreaChart>
          </ResponsiveContainer>
        )}
      </div>
    </div>
  );
}
