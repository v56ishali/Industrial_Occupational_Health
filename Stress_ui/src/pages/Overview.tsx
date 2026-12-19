import React, { useState, useEffect } from 'react';
import {
  Users,
  Video,
  CheckCircle2,
  AlertTriangle,
  AlertOctagon,
  Bell,
  ArrowRight,
  Shield,
  Activity,
  Cpu,
  Database,
  Radio
} from 'lucide-react';
import { useMonitoring } from '../context/MonitoringContext';
import { StatCard } from '../components/common/StatCard';
import { StressDonutChart } from '../components/charts/StressDonutChart';
import { StressTrendChart } from '../components/charts/StressTrendChart';
import { CameraCard } from '../components/monitoring/CameraCard';
import { api } from '../services/api';
import { useNavigate } from 'react-router-dom';

export const Overview: React.FC = () => {
  const { stats, cameras, alerts } = useMonitoring();
  const navigate = useNavigate();

  const [analyticsData, setAnalyticsData] = useState<any[]>([]);

  useEffect(() => {
    api.getAnalytics('today').then(setAnalyticsData);
  }, []);

  return (
    <div className="space-y-6">
      {/* Top Title */}
      <div>
        <h1 className="text-xl font-bold tracking-tight text-slate-900">
          Overview
        </h1>
        <p className="text-xs text-slate-500 mt-0.5">
          Real-time workplace wellness indicators.
        </p>
      </div>

      {/* KPI Cards */}
      <div className="grid grid-cols-2 sm:grid-cols-3 lg:grid-cols-6 gap-3 sm:gap-4">
        <StatCard
          title="Active Cameras"
          value={`${stats.onlineCameras}/${stats.totalCameras}`}
          subtitle="Online streams"
          icon={Video}
          accentColor="teal"
          onClick={() => navigate('/cameras')}
        />
        <StatCard
          title="People Monitored"
          value={stats.totalMonitored}
          subtitle="In camera view"
          icon={Users}
          accentColor="slate"
          onClick={() => navigate('/monitoring')}
        />
        <StatCard
          title="Normal"
          value={stats.normalCount}
          subtitle="< 33 Score"
          icon={CheckCircle2}
          accentColor="emerald"
          onClick={() => navigate('/monitoring')}
        />
        <StatCard
          title="Acute"
          value={stats.acuteCount}
          subtitle="33 – 65.9 Score"
          icon={AlertTriangle}
          accentColor="amber"
          onClick={() => navigate('/monitoring')}
        />
        <StatCard
          title="Chronic"
          value={stats.chronicCount}
          subtitle="≥ 66 Score"
          icon={AlertOctagon}
          accentColor="rose"
          onClick={() => navigate('/monitoring')}
        />
        <StatCard
          title="Active Alerts"
          value={stats.activeAlertsCount}
          subtitle="Pending review"
          icon={Bell}
          accentColor="indigo"
          onClick={() => navigate('/alerts')}
        />
      </div>

      {/* Row 2: Distribution Donut & Longitudinal Trend */}
      <div className="grid grid-cols-1 lg:grid-cols-3 gap-6">
        {/* Stress Distribution */}
        <div className="bg-white p-5 rounded-2xl border border-slate-200/80 shadow-xs flex flex-col justify-between">
          <div>
            <div className="flex items-center justify-between mb-4">
              <h3 className="text-sm font-bold text-slate-900">Stress Indicator Distribution</h3>
            </div>
            <StressDonutChart
              normalCount={stats.normalCount}
              acuteCount={stats.acuteCount}
              chronicCount={stats.chronicCount}
            />
          </div>

          <div className="mt-4 pt-3 border-t border-slate-100 flex items-center justify-between text-xs text-slate-500">
            <span>Average Workplace Score:</span>
            <span className="font-bold text-slate-900 font-mono text-sm">{stats.avgStressScore} / 100</span>
          </div>
        </div>

        {/* Today's Stress Trend */}
        <div className="lg:col-span-2 bg-white p-5 rounded-2xl border border-slate-200/80 shadow-xs flex flex-col justify-between">
          <div className="flex items-center justify-between mb-2">
            <div>
              <h3 className="text-sm font-bold text-slate-900">Today's Stress Trend</h3>
              <p className="text-xs text-slate-500">Time vs Average Workplace Stress Score</p>
            </div>
            <button
              onClick={() => navigate('/analytics')}
              className="text-xs font-semibold text-teal-600 hover:text-teal-700 flex items-center gap-1"
            >
              <span>Full Analytics</span>
              <ArrowRight className="w-3.5 h-3.5" />
            </button>
          </div>

          <StressTrendChart data={analyticsData} height={210} />

          <div className="mt-2 pt-2 border-t border-slate-100 flex items-center justify-between text-[11px] text-slate-400">
            <span>Thresholds: Normal (&lt;33) • Acute (33–65.9) • Chronic (≥66)</span>
            <span className="font-medium text-slate-600">Peak Observed: 15:00</span>
          </div>
        </div>
      </div>

      {/* Row 3: Live Monitoring Preview */}
      <div className="space-y-3">
        <div className="flex items-center justify-between">
          <div>
            <h3 className="text-sm font-bold text-slate-900">Live Monitoring</h3>
            <p className="text-xs text-slate-500">Active multi-person workplace camera feeds</p>
          </div>
          <button
            onClick={() => navigate('/monitoring')}
            className="text-xs font-semibold text-teal-600 hover:text-teal-700 flex items-center gap-1"
          >
            <span>View All Cameras</span>
            <ArrowRight className="w-3.5 h-3.5" />
          </button>
        </div>

        <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-4">
          {cameras.slice(0, 3).map((cam) => (
            <CameraCard key={cam.id} camera={cam} />
          ))}
        </div>
      </div>

      {/* Row 4: Recent Alerts & Compact System Status */}
      <div className="grid grid-cols-1 lg:grid-cols-3 gap-6">
        {/* Recent Alerts */}
        <div className="lg:col-span-2 bg-white p-5 rounded-2xl border border-slate-200/80 shadow-xs space-y-3">
          <div className="flex items-center justify-between border-b border-slate-100 pb-2">
            <h3 className="text-sm font-bold text-slate-900">Recent Alerts</h3>
            <button
              onClick={() => navigate('/alerts')}
              className="text-xs font-semibold text-teal-600 hover:text-teal-700"
            >
              View all alerts →
            </button>
          </div>

          <div className="space-y-2">
            {alerts.slice(0, 3).map((alert) => (
              <div
                key={alert.id}
                onClick={() => navigate('/alerts')}
                className="p-3 bg-slate-50 hover:bg-slate-100/80 border border-slate-200/60 rounded-xl cursor-pointer transition-colors text-xs space-y-1"
              >
                <div className="flex items-center justify-between">
                  <span className="font-bold text-slate-800">{alert.type}</span>
                  <span className="text-[10px] text-slate-400">{alert.timestamp}</span>
                </div>
                <p className="text-slate-600 text-[11px] line-clamp-1">{alert.description}</p>
                <div className="flex items-center justify-between text-[10px] text-slate-500 pt-0.5">
                  <span className="font-mono bg-white px-1.5 py-0.2 rounded border border-slate-200">
                    {alert.anonymousId || alert.cameraId}
                  </span>
                  <span>{alert.cameraName}</span>
                </div>
              </div>
            ))}
          </div>
        </div>

        {/* Compact System Status */}
        <div className="bg-white p-5 rounded-2xl border border-slate-200/80 shadow-xs space-y-3 text-xs">
          <div className="flex items-center justify-between border-b border-slate-100 pb-2">
            <h3 className="text-sm font-bold text-slate-900">System Status</h3>
            <span className="text-[10px] font-bold px-2 py-0.5 rounded-full bg-emerald-50 text-emerald-700 border border-emerald-200">
              Operational
            </span>
          </div>

          <div className="space-y-2 text-slate-600">
            <div className="flex items-center justify-between py-1 border-b border-slate-50">
              <div className="flex items-center gap-1.5">
                <Cpu className="w-3.5 h-3.5 text-teal-600" />
                <span>AI Backend:</span>
              </div>
              <span className="font-semibold text-emerald-700">Connected</span>
            </div>

            <div className="flex items-center justify-between py-1 border-b border-slate-50">
              <div className="flex items-center gap-1.5">
                <Database className="w-3.5 h-3.5 text-indigo-600" />
                <span>Database:</span>
              </div>
              <span className="font-semibold text-slate-800 font-mono">SQLite (Active)</span>
            </div>

            <div className="flex items-center justify-between py-1 border-b border-slate-50">
              <div className="flex items-center gap-1.5">
                <Radio className="w-3.5 h-3.5 text-purple-600" />
                <span>WebSocket Stream:</span>
              </div>
              <span className="font-semibold text-teal-700 font-mono">1.2s Broadcast</span>
            </div>

            <div className="flex items-center justify-between py-1">
              <div className="flex items-center gap-1.5">
                <Video className="w-3.5 h-3.5 text-amber-600" />
                <span>Video Retention:</span>
              </div>
              <span className="font-semibold text-slate-700">In-Memory Only</span>
            </div>
          </div>
        </div>
      </div>
    </div>
  );
};
