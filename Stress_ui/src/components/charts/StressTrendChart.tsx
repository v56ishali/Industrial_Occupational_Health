import React from 'react';
import {
  ResponsiveContainer,
  AreaChart,
  Area,
  XAxis,
  YAxis,
  Tooltip,
  CartesianGrid,
  ReferenceLine
} from 'recharts';

interface StressTrendChartProps {
  data: Array<{
    time?: string;
    date?: string;
    avgStress?: number;
    stressScore?: number;
  }>;
  height?: number;
  showThresholds?: boolean;
}

export const StressTrendChart: React.FC<StressTrendChartProps> = ({
  data,
  height = 240,
  showThresholds = true,
}) => {
  return (
    <div style={{ width: '100%', height }}>
      <ResponsiveContainer width="100%" height="100%">
        <AreaChart data={data} margin={{ top: 10, right: 10, left: -20, bottom: 0 }}>
          <defs>
            <linearGradient id="stressGrad" x1="0" y1="0" x2="0" y2="1">
              <stop offset="5%" stopColor="#0d9488" stopOpacity={0.3} />
              <stop offset="95%" stopColor="#0d9488" stopOpacity={0.0} />
            </linearGradient>
          </defs>

          <CartesianGrid strokeDasharray="3 3" stroke="#f1f5f9" vertical={false} />
          <XAxis
            dataKey="time"
            tick={{ fontSize: 11, fill: '#64748b' }}
            axisLine={{ stroke: '#e2e8f0' }}
            tickLine={false}
          />
          <YAxis
            domain={[0, 100]}
            tick={{ fontSize: 11, fill: '#64748b' }}
            axisLine={false}
            tickLine={false}
          />

          <Tooltip
            content={({ active, payload, label }) => {
              if (active && payload && payload.length) {
                const val = Number(payload[0].value);
                let badgeClass = 'text-emerald-400';
                let tier = 'Normal Indicator';
                if (val >= 66) {
                  badgeClass = 'text-rose-400';
                  tier = 'Chronic Stress Indicator';
                } else if (val >= 33) {
                  badgeClass = 'text-amber-400';
                  tier = 'Acute Stress Indicator';
                }

                return (
                  <div className="bg-slate-900 text-white text-xs px-3 py-2 rounded-lg shadow-xl border border-slate-700">
                    <div className="text-slate-400 font-mono">{label}</div>
                    <div className="font-bold text-sm text-white mt-0.5">
                      Score: {val.toFixed(1)} / 100
                    </div>
                    <div className={`text-[11px] font-medium mt-1 ${badgeClass}`}>{tier}</div>
                  </div>
                );
              }
              return null;
            }}
          />

          {showThresholds && (
            <>
              <ReferenceLine y={33} stroke="#f59e0b" strokeDasharray="3 3" strokeOpacity={0.6} />
              <ReferenceLine y={66} stroke="#ef4444" strokeDasharray="3 3" strokeOpacity={0.6} />
            </>
          )}

          <Area
            type="monotone"
            dataKey={(d) => d.avgStress ?? d.stressScore}
            stroke="#0d9488"
            strokeWidth={2.5}
            fillOpacity={1}
            fill="url(#stressGrad)"
          />
        </AreaChart>
      </ResponsiveContainer>
    </div>
  );
};
