import { Cell, Pie, PieChart, ResponsiveContainer, Tooltip } from "recharts";
import { REPAIR_STATUS_META } from "../../../utils/constants";
import "./RepairStatusChart.css";

const STATUS_COLORS = {
  in_progress: "#7C3AED",
  completed: "#16A34A",
};

export function RepairStatusChart({ data = [] }) {
  const chartData = data.map((d) => ({
    ...d,
    label: REPAIR_STATUS_META[d.status]?.label || d.status,
    color: STATUS_COLORS[d.status] || "#6B7280",
  }));

  return (
    <div className="nanu-status-chart card">
      <div>
        <h3 className="section-heading">Repair Status Distribution</h3>
        <p className="nanu-status-chart__sub">Breakdown across current workshop stages</p>
      </div>

      {chartData.length === 0 ? (
        <div className="nanu-status-chart__empty">No repair records yet.</div>
      ) : (
        <div className="nanu-status-chart__content">
          <div className="nanu-status-chart__pie">
            <ResponsiveContainer width="100%" height={200}>
              <PieChart>
                <Pie
                  data={chartData}
                  dataKey="count"
                  nameKey="label"
                  innerRadius={52}
                  outerRadius={80}
                  paddingAngle={3}
                >
                  {chartData.map((entry) => (
                    <Cell key={entry.status} fill={entry.color} />
                  ))}
                </Pie>
                <Tooltip />
              </PieChart>
            </ResponsiveContainer>
          </div>
          <ul className="nanu-status-chart__legend">
            {chartData.map((item) => (
              <li key={item.status} className="nanu-status-chart__legend-row">
                <span className="nanu-status-chart__legend-left">
                  <span className="nanu-status-chart__dot" style={{ background: item.color }} />
                  <span>{item.label}</span>
                </span>
                <strong className="tabular-nums">{item.count}</strong>
              </li>
            ))}
          </ul>
        </div>
      )}
    </div>
  );
}
