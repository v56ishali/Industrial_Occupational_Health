import React, { useState, useEffect } from 'react';
import {
  X,
  User,
  Heart,
  Activity,
  Eye,
  Smile,
  Compass,
  ArrowRight,
  TrendingUp,
  TrendingDown,
  Minus,
  Sparkles,
  Shield,
  Layers,
  FileText
} from 'lucide-react';
import { useMonitoring } from '../../context/MonitoringContext';
import { StressBadge } from '../common/StressBadge';
import { SHAPContribution } from '../../types';
import { api } from '../../services/api';
import {
  ResponsiveContainer,
  AreaChart,
  Area,
  LineChart,
  Line,
  XAxis,
  YAxis,
  Tooltip,
  CartesianGrid
} from 'recharts';

export const PersonDetailDrawer: React.FC = () => {
  const { selectedPerson, isDrawerOpen, closePersonDrawer } = useMonitoring();
  const [historyData, setHistoryData] = useState<any[]>([]);
  const [shapData, setShapData] = useState<SHAPContribution[]>([]);
  const [activeTab, setActiveTab] = useState<'metrics' | 'contributions'>('metrics');

  useEffect(() => {
    if (selectedPerson) {
      api.getPersonHistory(selectedPerson.stressScore).then(setHistoryData);
      api.getPersonSHAP(selectedPerson).then(setShapData);
    }
  }, [selectedPerson]);

  if (!isDrawerOpen || !selectedPerson) return null;

  return (
    <div className="fixed inset-0 z-50 overflow-hidden flex justify-end">
      {/* Backdrop */}
      <div
        onClick={closePersonDrawer}
        className="fixed inset-0 bg-slate-900/40 backdrop-blur-xs transition-opacity animate-in fade-in"
      />

      {/* Right Drawer Panel */}
      <div className="relative w-full max-w-lg bg-white shadow-2xl border-l border-slate-200 z-10 flex flex-col h-full animate-in slide-in-from-right duration-200">
        {/* Drawer Header */}
        <div className="px-6 py-4 border-b border-slate-200/80 bg-slate-50/70 flex items-center justify-between">
          <div className="flex items-center gap-3">
            <div className="w-10 h-10 rounded-xl bg-teal-600 text-white font-mono font-bold text-sm flex items-center justify-center shadow-xs">
              {selectedPerson.anonymousId}
            </div>
            <div>
              <div className="flex items-center gap-2">
                <h3 className="font-bold text-base text-slate-900">{selectedPerson.anonymousId}</h3>
                <StressBadge level={selectedPerson.stressLevel} score={selectedPerson.stressScore} size="sm" />
              </div>
              <p className="text-xs text-slate-500 mt-0.5">
                {selectedPerson.department} • {selectedPerson.zone} ({selectedPerson.cameraName})
              </p>
            </div>
          </div>

          <button
            onClick={closePersonDrawer}
            className="p-1.5 text-slate-400 hover:text-slate-700 hover:bg-slate-200/60 rounded-lg transition-colors"
          >
            <X className="w-5 h-5" />
          </button>
        </div>

        {/* Drawer Tabs */}
        <div className="flex border-b border-slate-200 text-xs font-semibold px-6 bg-white">
          <button
            onClick={() => setActiveTab('metrics')}
            className={`py-3 px-3 border-b-2 transition-colors ${
              activeTab === 'metrics'
                ? 'border-teal-600 text-teal-700'
                : 'border-transparent text-slate-500 hover:text-slate-800'
            }`}
          >
            Live Physiological & Behavioral Metrics
          </button>
          <button
            onClick={() => setActiveTab('contributions')}
            className={`py-3 px-3 border-b-2 transition-colors ${
              activeTab === 'contributions'
                ? 'border-teal-600 text-teal-700'
                : 'border-transparent text-slate-500 hover:text-slate-800'
            }`}
          >
            Contributing Indicators (SHAP)
          </button>
        </div>

        {/* Drawer Body Scroll */}
        <div className="flex-1 overflow-y-auto p-6 space-y-6">
          {activeTab === 'metrics' && (
            <>
              {/* Primary Metric Score Cards */}
              <div className="grid grid-cols-3 gap-3">
                <div className="p-3 bg-slate-50 rounded-xl border border-slate-200/80">
                  <div className="flex items-center justify-between text-[10px] uppercase font-bold text-slate-500">
                    <span>POS-rPPG HR</span>
                    <Heart className="w-3.5 h-3.5 text-rose-500" />
                  </div>
                  <div className="mt-1 text-xl font-bold text-slate-900 font-mono">
                    {selectedPerson.heartRate} <span className="text-[10px] font-normal text-slate-400">BPM</span>
                  </div>
                </div>

                <div className="p-3 bg-slate-50 rounded-xl border border-slate-200/80">
                  <div className="flex items-center justify-between text-[10px] uppercase font-bold text-slate-500">
                    <span>HRV SDNN</span>
                    <Activity className="w-3.5 h-3.5 text-teal-600" />
                  </div>
                  <div className="mt-1 text-xl font-bold text-slate-900 font-mono">
                    {selectedPerson.hrv} <span className="text-[10px] font-normal text-slate-400">ms</span>
                  </div>
                </div>

                <div className="p-3 bg-slate-50 rounded-xl border border-slate-200/80">
                  <div className="flex items-center justify-between text-[10px] uppercase font-bold text-slate-500">
                    <span>EAR (Blink)</span>
                    <Eye className="w-3.5 h-3.5 text-indigo-500" />
                  </div>
                  <div className="mt-1 text-xl font-bold text-slate-900 font-mono">
                    {selectedPerson.ear}
                  </div>
                </div>
              </div>

              {/* Secondary Metrics Row */}
              <div className="grid grid-cols-3 gap-3 text-xs">
                <div className="p-2.5 bg-slate-50 rounded-lg border border-slate-200/60">
                  <span className="text-[10px] text-slate-500 block">MAR (Yawn)</span>
                  <span className="font-bold text-slate-800 font-mono">{selectedPerson.mar}</span>
                  <span className="text-[10px] text-slate-400 block mt-0.5">{selectedPerson.yawnCount} yawns</span>
                </div>

                <div className="p-2.5 bg-slate-50 rounded-lg border border-slate-200/60">
                  <span className="text-[10px] text-slate-500 block">3D Head Pose</span>
                  <span className="font-bold text-slate-800 font-mono text-[11px]">
                    P:{selectedPerson.headPose.pitch}° Y:{selectedPerson.headPose.yaw}°
                  </span>
                  <span className="text-[10px] text-slate-400 block mt-0.5">Roll: {selectedPerson.headPose.roll}°</span>
                </div>

                <div className="p-2.5 bg-slate-50 rounded-lg border border-slate-200/60">
                  <span className="text-[10px] text-slate-500 block">Affect State</span>
                  <span className="font-bold text-slate-800 capitalize">{selectedPerson.emotion}</span>
                  <span className="text-[10px] text-teal-700 block mt-0.5">Tension: {selectedPerson.facialTension}</span>
                </div>
              </div>

              {/* Stress Score Trend Chart */}
              <div className="space-y-2 pt-2">
                <div className="flex items-center justify-between">
                  <h4 className="text-xs font-bold text-slate-900">Recent Stress Score Trend</h4>
                  <span className="text-[10px] text-slate-400 font-mono">Evaluation Timeline</span>
                </div>
                <div className="h-40 bg-slate-50/50 rounded-xl border border-slate-200/70 p-2">
                  <ResponsiveContainer width="100%" height="100%">
                    <AreaChart data={historyData} margin={{ top: 5, right: 5, left: -25, bottom: 0 }}>
                      <defs>
                        <linearGradient id="drawerStress" x1="0" y1="0" x2="0" y2="1">
                          <stop offset="5%" stopColor="#0d9488" stopOpacity={0.4} />
                          <stop offset="95%" stopColor="#0d9488" stopOpacity={0.0} />
                        </linearGradient>
                      </defs>
                      <CartesianGrid strokeDasharray="3 3" stroke="#f1f5f9" vertical={false} />
                      <XAxis dataKey="time" tick={{ fontSize: 9, fill: '#94a3b8' }} tickLine={false} />
                      <YAxis domain={[0, 100]} tick={{ fontSize: 9, fill: '#94a3b8' }} tickLine={false} />
                      <Tooltip />
                      <Area type="monotone" dataKey="stressScore" stroke="#0d9488" strokeWidth={2} fill="url(#drawerStress)" />
                    </AreaChart>
                  </ResponsiveContainer>
                </div>
              </div>

              {/* Physiological (HR & HRV) Dual Chart */}
              <div className="space-y-2">
                <div className="flex items-center justify-between">
                  <h4 className="text-xs font-bold text-slate-900">Physiological Dynamics (HR vs HRV)</h4>
                  <span className="text-[10px] text-slate-400 font-mono">BPM / ms</span>
                </div>
                <div className="h-40 bg-slate-50/50 rounded-xl border border-slate-200/70 p-2">
                  <ResponsiveContainer width="100%" height="100%">
                    <LineChart data={historyData} margin={{ top: 5, right: 5, left: -25, bottom: 0 }}>
                      <CartesianGrid strokeDasharray="3 3" stroke="#f1f5f9" vertical={false} />
                      <XAxis dataKey="time" tick={{ fontSize: 9, fill: '#94a3b8' }} tickLine={false} />
                      <YAxis domain={[40, 120]} tick={{ fontSize: 9, fill: '#94a3b8' }} tickLine={false} />
                      <Tooltip />
                      <Line type="monotone" dataKey="heartRate" name="Heart Rate (BPM)" stroke="#f43f5e" strokeWidth={2} dot={false} />
                      <Line type="monotone" dataKey="hrv" name="HRV SDNN (ms)" stroke="#0d9488" strokeWidth={2} dot={false} />
                    </LineChart>
                  </ResponsiveContainer>
                </div>
              </div>
            </>
          )}

          {activeTab === 'contributions' && (
            <div className="space-y-4">
              <div className="p-3 bg-teal-50/60 rounded-xl border border-teal-100 text-xs text-teal-950 leading-relaxed">
                <strong>SHAP Model Explainability:</strong> Relative weights of features contributing to this subject's instantaneous classification score.
              </div>

              <div className="space-y-3">
                {shapData.map((item) => (
                  <div key={item.displayName} className="space-y-1 text-xs">
                    <div className="flex items-center justify-between">
                      <span className="font-semibold text-slate-800">{item.displayName}</span>
                      <span className="font-mono text-[11px] text-slate-500">
                        {item.value} {item.unit}
                      </span>
                    </div>

                    {/* Progress Bar */}
                    <div className="h-2 w-full bg-slate-100 rounded-full overflow-hidden">
                      <div
                        className={`h-full rounded-full transition-all duration-300 ${
                          item.impactDirection === 'increases'
                            ? 'bg-gradient-to-r from-amber-400 to-rose-500'
                            : 'bg-gradient-to-r from-emerald-400 to-teal-500'
                        }`}
                        style={{ width: `${item.impactScore}%` }}
                      />
                    </div>
                    <p className="text-[10px] text-slate-500 leading-tight">{item.description}</p>
                  </div>
                ))}
              </div>
            </div>
          )}
        </div>

        {/* Drawer Footer Notice */}
        <div className="p-4 border-t border-slate-200/80 bg-slate-50/70 text-[11px] text-slate-500 flex items-center justify-between">
          <div className="flex items-center gap-1.5">
            <Shield className="w-3.5 h-3.5 text-teal-600 shrink-0" />
            <span>Non-contact optical telemetry</span>
          </div>
          <button
            onClick={closePersonDrawer}
            className="px-3 py-1.5 bg-slate-200 hover:bg-slate-300 text-slate-800 font-semibold rounded-lg transition-colors text-xs"
          >
            Close Inspector
          </button>
        </div>
      </div>
    </div>
  );
};
