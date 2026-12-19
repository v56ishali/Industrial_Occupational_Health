import React from 'react';
import { ResponsiveContainer, PieChart, Pie, Cell, Tooltip } from 'recharts';

interface StressDonutChartProps {
  normalCount: number;
  acuteCount: number;
  chronicCount: number;
  size?: number;
}

export const StressDonutChart: React.FC<StressDonutChartProps> = ({
  normalCount,
  acuteCount,
  chronicCount,
}) => {
  const total = normalCount + acuteCount + chronicCount;

  const data = [
    { name: 'Normal', value: normalCount, color: '#10b981', label: 'Normal (< 33)' },
    { name: 'Acute Stress', value: acuteCount, color: '#f59e0b', label: 'Acute (33-65.9)' },
    { name: 'Chronic Stress', value: chronicCount, color: '#ef4444', label: 'Chronic (≥ 66)' },
  ];

  return (
    <div className="w-full flex flex-col sm:flex-row items-center justify-between gap-4">
      {/* Chart Canvas */}
      <div className="relative w-44 h-44 shrink-0">
        <ResponsiveContainer width="100%" height="100%">
          <PieChart>
            <Pie
              data={data}
              innerRadius={50}
              outerRadius={70}
              paddingAngle={4}
              dataKey="value"
              stroke="none"
            >
              {data.map((entry, index) => (
                <Cell key={`cell-${index}`} fill={entry.color} />
              ))}
            </Pie>
            <Tooltip
              content={({ active, payload }) => {
                if (active && payload && payload.length) {
                  const item = payload[0].payload;
                  const pct = total > 0 ? ((item.value / total) * 100).toFixed(1) : '0';
                  return (
                    <div className="bg-slate-900 text-white text-xs px-2.5 py-1.5 rounded-lg shadow-lg border border-slate-700">
                      <div className="font-semibold">{item.name}</div>
                      <div className="text-slate-300">{item.value} subjects ({pct}%)</div>
                    </div>
                  );
                }
                return null;
              }}
            />
          </PieChart>
        </ResponsiveContainer>

        {/* Center Total Number */}
        <div className="absolute inset-0 flex flex-col items-center justify-center pointer-events-none">
          <span className="text-2xl font-bold text-slate-900">{total}</span>
          <span className="text-[10px] text-slate-500 font-medium uppercase tracking-wider">Subjects</span>
        </div>
      </div>

      {/* Legend & Breakdown Stats */}
      <div className="flex-1 w-full space-y-2">
        {data.map((item) => {
          const pct = total > 0 ? ((item.value / total) * 100).toFixed(0) : 0;
          return (
            <div key={item.name} className="flex items-center justify-between text-xs py-1 px-2 rounded-lg hover:bg-slate-50">
              <div className="flex items-center gap-2">
                <span className="w-2.5 h-2.5 rounded-full" style={{ backgroundColor: item.color }} />
                <span className="font-medium text-slate-700">{item.name}</span>
              </div>
              <div className="flex items-center gap-2">
                <span className="font-semibold text-slate-900">{item.value}</span>
                <span className="text-slate-400 text-[11px] w-10 text-right">({pct}%)</span>
              </div>
            </div>
          );
        })}
      </div>
    </div>
  );
};
