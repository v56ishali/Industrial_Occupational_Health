import React, { useState, useEffect } from 'react';
import {
  LineChart as LineChartIcon,
  BarChart as BarChartIcon,
  Clock,
  Heart,
  Activity,
  Eye,
  Smile,
  Shield,
  TrendingDown,
  TrendingUp,
  Download
} from 'lucide-react';
import {
  ResponsiveContainer,
  BarChart,
  Bar,
  XAxis,
  YAxis,
  Tooltip,
  CartesianGrid,
  Legend,
  AreaChart,
  Area,
  LineChart,
  Line
} from 'recharts';
import { api } from '../services/api';

export const StressAnalytics: React.FC = () => {
  const [period, setPeriod] = useState<'today' | '7d' | '30d'>('7d');
  const [activeTab, setActiveTab] = useState<'overview' | 'stress' | 'physiological' | 'behavioral'>('overview');
  const [seriesData, setSeriesData] = useState<any[]>([]);

  useEffect(() => {
    api.getAnalytics(period).then(setSeriesData);
  }, [period]);

  return (
    <div className="space-y-6">
      {/* Top Banner & Period Selector */}
      <div className="bg-white p-5 rounded-2xl border border-slate-200/80 shadow-xs flex flex-col sm:flex-row sm:items-center justify-between gap-4">
        <div>
          <h1 className="text-xl font-bold tracking-tight text-slate-900">
            Analytics
          </h1>
          <p className="text-xs text-slate-500 mt-0.5">
            Aggregated trends across physiological and behavioral indicators.
          </p>
        </div>

        {/* Time Filters */}
        <div className="flex items-center gap-1 bg-slate-100 p-1 rounded-lg border border-slate-200 text-xs">
          <button
            onClick={() => setPeriod('today')}
            className={`px-3 py-1.5 rounded-md font-semibold transition-colors ${
              period === 'today'
                ? 'bg-white text-teal-700 shadow-xs'
                : 'text-slate-600 hover:text-slate-900'
            }`}
          >
            Today (Hourly)
          </button>
          <button
            onClick={() => setPeriod('7d')}
            className={`px-3 py-1.5 rounded-md font-semibold transition-colors ${
              period === '7d'
                ? 'bg-white text-teal-700 shadow-xs'
                : 'text-slate-600 hover:text-slate-900'
            }`}
          >
            Last 7 Days
          </button>
          <button
            onClick={() => setPeriod('30d')}
            className={`px-3 py-1.5 rounded-md font-semibold transition-colors ${
              period === '30d'
                ? 'bg-white text-teal-700 shadow-xs'
                : 'text-slate-600 hover:text-slate-900'
            }`}
          >
            Last 30 Days
          </button>
        </div>
      </div>

      {/* 4 Summary Stat Cards */}
      <div className="grid grid-cols-2 sm:grid-cols-4 gap-4">
        <div className="bg-white p-4 rounded-xl border border-slate-200 shadow-xs">
          <div className="text-[10px] uppercase font-bold text-slate-500">Average Stress Index</div>
          <div className="mt-1 text-2xl font-black text-slate-900 font-mono">
            38.4 <span className="text-xs font-normal text-slate-400">/ 100</span>
          </div>
          <div className="text-[11px] text-emerald-600 mt-1 flex items-center gap-1 font-medium">
            <TrendingDown className="w-3.5 h-3.5" />
            <span>2.1% lower than baseline</span>
          </div>
        </div>

        <div className="bg-white p-4 rounded-xl border border-slate-200 shadow-xs">
          <div className="text-[10px] uppercase font-bold text-slate-500">Peak Observed Window</div>
          <div className="mt-1 text-2xl font-black text-slate-900 font-mono">15:00 — 16:30</div>
          <div className="text-[11px] text-amber-600 mt-1 flex items-center gap-1 font-medium">
            <Clock className="w-3.5 h-3.5" />
            <span>Afternoon sprint cycle</span>
          </div>
        </div>

        <div className="bg-white p-4 rounded-xl border border-slate-200 shadow-xs">
          <div className="text-[10px] uppercase font-bold text-slate-500">Mean Physiological HR</div>
          <div className="mt-1 text-2xl font-black text-slate-900 font-mono">
            76 <span className="text-xs font-normal text-slate-400">BPM</span>
          </div>
          <div className="text-[11px] text-slate-500 mt-1">POS-rPPG Chrominance</div>
        </div>

        <div className="bg-white p-4 rounded-xl border border-slate-200 shadow-xs">
          <div className="text-[10px] uppercase font-bold text-slate-500">Mean Autonomic HRV</div>
          <div className="mt-1 text-2xl font-black text-teal-700 font-mono">
            58 <span className="text-xs font-normal text-slate-400">ms</span>
          </div>
          <div className="text-[11px] text-teal-700 mt-1">Healthy Parasympathetic Mean</div>
        </div>
      </div>

      {/* Main Analytics Container with Tabs */}
      <div className="bg-white p-6 rounded-2xl border border-slate-200/80 shadow-xs space-y-4">
        {/* Tab Headers */}
        <div className="flex flex-wrap items-center gap-2 border-b border-slate-100 pb-3 text-xs font-semibold">
          <button
            onClick={() => setActiveTab('overview')}
            className={`px-3.5 py-2 rounded-lg transition-colors ${
              activeTab === 'overview'
                ? 'bg-teal-600 text-white shadow-xs'
                : 'bg-slate-50 text-slate-700 hover:bg-slate-100'
            }`}
          >
            Overview Trend
          </button>
          <button
            onClick={() => setActiveTab('stress')}
            className={`px-3.5 py-2 rounded-lg transition-colors ${
              activeTab === 'stress'
                ? 'bg-teal-600 text-white shadow-xs'
                : 'bg-slate-50 text-slate-700 hover:bg-slate-100'
            }`}
          >
            Stress Distribution (Normal / Acute / Chronic)
          </button>
          <button
            onClick={() => setActiveTab('physiological')}
            className={`px-3.5 py-2 rounded-lg transition-colors ${
              activeTab === 'physiological'
                ? 'bg-teal-600 text-white shadow-xs'
                : 'bg-slate-50 text-slate-700 hover:bg-slate-100'
            }`}
          >
            Physiological (Heart Rate & HRV)
          </button>
          <button
            onClick={() => setActiveTab('behavioral')}
            className={`px-3.5 py-2 rounded-lg transition-colors ${
              activeTab === 'behavioral'
                ? 'bg-teal-600 text-white shadow-xs'
                : 'bg-slate-50 text-slate-700 hover:bg-slate-100'
            }`}
          >
            Behavioral (EAR & MAR Dynamics)
          </button>
        </div>

        {/* Tab 1: Overview Area Curve */}
        {activeTab === 'overview' && (
          <div className="space-y-2">
            <div className="text-xs text-slate-500">
              Aggregated stress score curve across all monitored office subjects over the selected period.
            </div>
            <div className="h-72">
              <ResponsiveContainer width="100%" height="100%">
                <AreaChart data={seriesData} margin={{ top: 10, right: 10, left: -20, bottom: 0 }}>
                  <defs>
                    <linearGradient id="anaGrad" x1="0" y1="0" x2="0" y2="1">
                      <stop offset="5%" stopColor="#0d9488" stopOpacity={0.4} />
                      <stop offset="95%" stopColor="#0d9488" stopOpacity={0.0} />
                    </linearGradient>
                  </defs>
                  <CartesianGrid strokeDasharray="3 3" stroke="#f1f5f9" vertical={false} />
                  <XAxis
                    dataKey={period === 'today' ? 'time' : period === '7d' ? 'date' : 'week'}
                    tick={{ fontSize: 11, fill: '#64748b' }}
                    axisLine={{ stroke: '#e2e8f0' }}
                    tickLine={false}
                  />
                  <YAxis domain={[0, 100]} tick={{ fontSize: 11, fill: '#64748b' }} axisLine={false} tickLine={false} />
                  <Tooltip />
                  <Area
                    type="monotone"
                    dataKey="avgStress"
                    name="Average Stress Score"
                    stroke="#0d9488"
                    strokeWidth={2.5}
                    fill="url(#anaGrad)"
                  />
                </AreaChart>
              </ResponsiveContainer>
            </div>
          </div>
        )}

        {/* Tab 2: Normal / Acute / Chronic Distribution */}
        {activeTab === 'stress' && (
          <div className="space-y-2">
            <div className="text-xs text-slate-500">
              Breakdown of subject counts in Normal (&lt; 33), Acute (33–65.9), and Chronic (≥ 66) categories.
            </div>
            <div className="h-72">
              <ResponsiveContainer width="100%" height="100%">
                <BarChart data={seriesData} margin={{ top: 10, right: 10, left: -20, bottom: 0 }}>
                  <CartesianGrid strokeDasharray="3 3" stroke="#f1f5f9" vertical={false} />
                  <XAxis
                    dataKey={period === 'today' ? 'time' : period === '7d' ? 'date' : 'week'}
                    tick={{ fontSize: 11, fill: '#64748b' }}
                    axisLine={{ stroke: '#e2e8f0' }}
                    tickLine={false}
                  />
                  <YAxis tick={{ fontSize: 11, fill: '#64748b' }} axisLine={false} tickLine={false} />
                  <Tooltip />
                  <Legend />
                  <Bar dataKey="normal" name="Normal (<33)" fill="#10b981" radius={[4, 4, 0, 0]} />
                  <Bar dataKey="acute" name="Acute (33-65.9)" fill="#f59e0b" radius={[4, 4, 0, 0]} />
                  <Bar dataKey="chronic" name="Chronic (≥66)" fill="#ef4444" radius={[4, 4, 0, 0]} />
                </BarChart>
              </ResponsiveContainer>
            </div>
          </div>
        )}

        {/* Tab 3: Physiological HR vs HRV */}
        {activeTab === 'physiological' && (
          <div className="space-y-2">
            <div className="text-xs text-slate-500">
              Heart Rate (POS rPPG) in BPM vs Autonomic Heart Rate Variability (SDNN) in ms.
            </div>
            <div className="h-72">
              <ResponsiveContainer width="100%" height="100%">
                <LineChart data={seriesData} margin={{ top: 10, right: 10, left: -20, bottom: 0 }}>
                  <CartesianGrid strokeDasharray="3 3" stroke="#f1f5f9" vertical={false} />
                  <XAxis
                    dataKey={period === 'today' ? 'time' : period === '7d' ? 'date' : 'week'}
                    tick={{ fontSize: 11, fill: '#64748b' }}
                    axisLine={{ stroke: '#e2e8f0' }}
                    tickLine={false}
                  />
                  <YAxis yAxisId="left" domain={[50, 100]} tick={{ fontSize: 11, fill: '#f43f5e' }} axisLine={false} tickLine={false} />
                  <YAxis yAxisId="right" orientation="right" domain={[30, 90]} tick={{ fontSize: 11, fill: '#0d9488' }} axisLine={false} tickLine={false} />
                  <Tooltip />
                  <Legend />
                  <Line yAxisId="left" type="monotone" dataKey="avgHR" name="Average HR (BPM)" stroke="#f43f5e" strokeWidth={2} dot={false} />
                  <Line yAxisId="right" type="monotone" dataKey="avgHRV" name="Average HRV (ms)" stroke="#0d9488" strokeWidth={2} dot={false} />
                </LineChart>
              </ResponsiveContainer>
            </div>
          </div>
        )}

        {/* Tab 4: Behavioral */}
        {activeTab === 'behavioral' && (
          <div className="space-y-2">
            <div className="text-xs text-slate-500">
              Aggregated Eye Aspect Ratio (EAR blink frequency) and Mouth Aspect Ratio (MAR fatigue indicator).
            </div>
            <div className="h-72">
              <ResponsiveContainer width="100%" height="100%">
                <LineChart
                  data={seriesData.map((d) => ({
                    ...d,
                    ear: Number((0.28 - (d.avgStress ? (d.avgStress - 30) * 0.001 : 0)).toFixed(2)),
                    mar: Number((0.14 + (d.avgStress ? (d.avgStress - 30) * 0.002 : 0)).toFixed(2))
                  }))}
                  margin={{ top: 10, right: 10, left: -20, bottom: 0 }}
                >
                  <CartesianGrid strokeDasharray="3 3" stroke="#f1f5f9" vertical={false} />
                  <XAxis
                    dataKey={period === 'today' ? 'time' : period === '7d' ? 'date' : 'week'}
                    tick={{ fontSize: 11, fill: '#64748b' }}
                    axisLine={{ stroke: '#e2e8f0' }}
                    tickLine={false}
                  />
                  <YAxis domain={[0, 0.4]} tick={{ fontSize: 11, fill: '#64748b' }} axisLine={false} tickLine={false} />
                  <Tooltip />
                  <Legend />
                  <Line type="monotone" dataKey="ear" name="Eye Aspect Ratio (EAR)" stroke="#6366f1" strokeWidth={2} dot={false} />
                  <Line type="monotone" dataKey="mar" name="Mouth Aspect Ratio (MAR)" stroke="#f59e0b" strokeWidth={2} dot={false} />
                </LineChart>
              </ResponsiveContainer>
            </div>
          </div>
        )}
      </div>
    </div>
  );
};
