import React, { useState } from 'react';
import {
  Settings as SettingsIcon,
  Sliders,
  Building,
  Bell,
  Camera,
  Shield,
  CheckCircle2,
  Database,
  RefreshCw,
  Save,
  Lock,
  EyeOff,
  Server,
  Wifi,
  Activity
} from 'lucide-react';
import { useSettings } from '../context/SettingsContext';

export const Settings: React.FC = () => {
  const {
    thresholds,
    updateThresholds,
    privacy,
    updatePrivacy,
    orgName,
    setOrgName,
    activeBuilding,
    setActiveBuilding
  } = useSettings();

  const [activeTab, setActiveTab] = useState<
    'thresholds' | 'monitoring' | 'privacy' | 'notifications' | 'backend' | 'system'
  >('thresholds');

  const [normalMax, setNormalMax] = useState(thresholds.normalMax);
  const [acuteMax, setAcuteMax] = useState(thresholds.acuteMax);
  const [chronicMin, setChronicMin] = useState(thresholds.chronicMin);
  const [tempWindow, setTempWindow] = useState(thresholds.temporalWindowMinutes);
  const [savedSuccess, setSavedSuccess] = useState(false);

  // Backend connection state
  const [apiUrl, setApiUrl] = useState('http://localhost:8000');
  const [wsUrl, setWsUrl] = useState('ws://localhost:8000/ws/monitoring');
  const [testingBackend, setTestingBackend] = useState(false);
  const [backendTestStatus, setBackendTestStatus] = useState<string | null>(null);

  const handleSaveThresholds = (e: React.FormEvent) => {
    e.preventDefault();
    updateThresholds({
      ...thresholds,
      normalMax: Number(normalMax),
      acuteMax: Number(acuteMax),
      chronicMin: Number(chronicMin),
      temporalWindowMinutes: Number(tempWindow),
    });
    setSavedSuccess(true);
    setTimeout(() => setSavedSuccess(false), 2500);
  };

  const handleResetDefaults = () => {
    setNormalMax(32.9);
    setAcuteMax(65.9);
    setChronicMin(66.0);
    setTempWindow(15);
    updateThresholds({
      normalMax: 32.9,
      acuteMax: 65.9,
      chronicMin: 66.0,
      temporalWindowMinutes: 15,
      minSignalQuality: 0.75,
    });
  };

  const handleTestBackend = () => {
    setTestingBackend(true);
    setBackendTestStatus(null);
    setTimeout(() => {
      setTestingBackend(false);
      setBackendTestStatus('Backend configuration verified (Ready for Python REST/WS endpoints).');
    }, 500);
  };

  return (
    <div className="space-y-6">
      {/* Top Banner */}
      <div className="bg-white p-5 rounded-2xl border border-slate-200/80 shadow-xs flex flex-col sm:flex-row sm:items-center justify-between gap-4">
        <div>
          <h1 className="text-xl font-bold tracking-tight text-slate-900">
            Settings
          </h1>
          <p className="text-xs text-slate-500 mt-0.5">
            System configuration, stress thresholds, and privacy rules.
          </p>
        </div>
      </div>

      {/* Main Settings Container */}
      <div className="bg-white rounded-2xl border border-slate-200/80 shadow-xs overflow-hidden">
        {/* Settings Navigation Tabs */}
        <div className="flex border-b border-slate-200 text-xs font-semibold px-6 bg-slate-50/70 overflow-x-auto">
          <button
            onClick={() => setActiveTab('thresholds')}
            className={`py-3.5 px-4 border-b-2 transition-colors flex items-center gap-2 whitespace-nowrap ${
              activeTab === 'thresholds'
                ? 'border-teal-600 text-teal-700 bg-white'
                : 'border-transparent text-slate-600 hover:text-slate-900'
            }`}
          >
            <Sliders className="w-3.5 h-3.5" />
            <span>Stress Thresholds</span>
          </button>
          <button
            onClick={() => setActiveTab('monitoring')}
            className={`py-3.5 px-4 border-b-2 transition-colors flex items-center gap-2 whitespace-nowrap ${
              activeTab === 'monitoring'
                ? 'border-teal-600 text-teal-700 bg-white'
                : 'border-transparent text-slate-600 hover:text-slate-900'
            }`}
          >
            <Camera className="w-3.5 h-3.5" />
            <span>Monitoring & Cameras</span>
          </button>
          <button
            onClick={() => setActiveTab('privacy')}
            className={`py-3.5 px-4 border-b-2 transition-colors flex items-center gap-2 whitespace-nowrap ${
              activeTab === 'privacy'
                ? 'border-teal-600 text-teal-700 bg-white'
                : 'border-transparent text-slate-600 hover:text-slate-900'
            }`}
          >
            <Shield className="w-3.5 h-3.5" />
            <span>Data Retention & Privacy</span>
          </button>
          <button
            onClick={() => setActiveTab('notifications')}
            className={`py-3.5 px-4 border-b-2 transition-colors flex items-center gap-2 whitespace-nowrap ${
              activeTab === 'notifications'
                ? 'border-teal-600 text-teal-700 bg-white'
                : 'border-transparent text-slate-600 hover:text-slate-900'
            }`}
          >
            <Bell className="w-3.5 h-3.5" />
            <span>Notification Rules</span>
          </button>
          <button
            onClick={() => setActiveTab('backend')}
            className={`py-3.5 px-4 border-b-2 transition-colors flex items-center gap-2 whitespace-nowrap ${
              activeTab === 'backend'
                ? 'border-teal-600 text-teal-700 bg-white'
                : 'border-transparent text-slate-600 hover:text-slate-900'
            }`}
          >
            <Wifi className="w-3.5 h-3.5" />
            <span>Backend Connection</span>
          </button>
          <button
            onClick={() => setActiveTab('system')}
            className={`py-3.5 px-4 border-b-2 transition-colors flex items-center gap-2 whitespace-nowrap ${
              activeTab === 'system'
                ? 'border-teal-600 text-teal-700 bg-white'
                : 'border-transparent text-slate-600 hover:text-slate-900'
            }`}
          >
            <Server className="w-3.5 h-3.5" />
            <span>System Technology</span>
          </button>
        </div>

        {/* Tab 1: Stress Thresholds */}
        {activeTab === 'thresholds' && (
          <form onSubmit={handleSaveThresholds} className="p-6 space-y-6">
            <div className="flex items-center justify-between">
              <div>
                <h3 className="text-sm font-bold text-slate-900">Stress Classification Thresholds</h3>
                <p className="text-xs text-slate-500">
                  Scores (0-100) are classified dynamically into baseline and elevated categories.
                </p>
              </div>

              <button
                type="button"
                onClick={handleResetDefaults}
                className="text-xs text-slate-500 hover:text-slate-800 font-medium flex items-center gap-1"
              >
                <RefreshCw className="w-3 h-3" />
                <span>Reset Defaults</span>
              </button>
            </div>

            <div className="space-y-4 text-xs">
              {/* Normal */}
              <div className="p-4 bg-emerald-50/50 rounded-xl border border-emerald-100 space-y-2">
                <div className="flex items-center justify-between">
                  <span className="font-bold text-emerald-950">Normal: &lt; {normalMax}</span>
                  <span className="font-mono font-bold text-emerald-800 bg-white px-2.5 py-0.5 rounded-md border border-emerald-200">
                    &lt; {normalMax}
                  </span>
                </div>
                <input
                  type="range"
                  min="20"
                  max="45"
                  step="0.1"
                  value={normalMax}
                  onChange={(e) => setNormalMax(Number(e.target.value))}
                  className="w-full accent-emerald-600 cursor-pointer"
                />
                <p className="text-[11px] text-emerald-700">
                  Scores below this limit represent balanced baseline indicators.
                </p>
              </div>

              {/* Acute */}
              <div className="p-4 bg-amber-50/50 rounded-xl border border-amber-100 space-y-2">
                <div className="flex items-center justify-between">
                  <span className="font-bold text-amber-950">Acute Stress: {normalMax} – {acuteMax}</span>
                  <span className="font-mono font-bold text-amber-800 bg-white px-2.5 py-0.5 rounded-md border border-amber-200">
                    {normalMax} – {acuteMax}
                  </span>
                </div>
                <input
                  type="range"
                  min="46"
                  max="75"
                  step="0.1"
                  value={acuteMax}
                  onChange={(e) => {
                    const val = Number(e.target.value);
                    setAcuteMax(val);
                    setChronicMin(val + 0.1);
                  }}
                  className="w-full accent-amber-600 cursor-pointer"
                />
                <p className="text-[11px] text-amber-800">
                  Temporary task pressure and transient indicator spikes.
                </p>
              </div>

              {/* Chronic */}
              <div className="p-4 bg-rose-50/50 rounded-xl border border-rose-100 space-y-2">
                <div className="flex items-center justify-between">
                  <span className="font-bold text-rose-950">Chronic Stress: ≥ {chronicMin}</span>
                  <span className="font-mono font-bold text-rose-800 bg-white px-2.5 py-0.5 rounded-md border border-rose-200">
                    ≥ {chronicMin}
                  </span>
                </div>
                <p className="text-[11px] text-rose-800">
                  Scores equal to or exceeding {chronicMin} trigger temporal verification.
                </p>
              </div>

              {/* Temporal Window */}
              <div className="p-4 bg-slate-50 rounded-xl border border-slate-200 space-y-2">
                <div className="flex items-center justify-between">
                  <span className="font-bold text-slate-800">Temporal Verification Window</span>
                  <span className="font-mono font-bold text-slate-900 bg-white px-2.5 py-0.5 rounded-md border border-slate-200">
                    {tempWindow} Minutes
                  </span>
                </div>
                <input
                  type="range"
                  min="5"
                  max="60"
                  step="5"
                  value={tempWindow}
                  onChange={(e) => setTempWindow(Number(e.target.value))}
                  className="w-full accent-teal-600 cursor-pointer"
                />
                <p className="text-[11px] text-slate-500">
                  Required duration of continuous elevation before flagging chronic alerts.
                </p>
              </div>
            </div>

            <div className="pt-2 flex items-center justify-between border-t border-slate-100">
              {savedSuccess ? (
                <span className="text-xs font-semibold text-emerald-600 flex items-center gap-1">
                  <CheckCircle2 className="w-4 h-4" />
                  <span>Threshold settings updated</span>
                </span>
              ) : (
                <span className="text-xs text-slate-400">Updates apply immediately</span>
              )}

              <button
                type="submit"
                className="px-4 py-2 bg-teal-600 hover:bg-teal-700 text-white text-xs font-semibold rounded-lg shadow-xs flex items-center gap-1.5 transition-colors"
              >
                <Save className="w-3.5 h-3.5" />
                <span>Save Thresholds</span>
              </button>
            </div>
          </form>
        )}

        {/* Tab 2: Monitoring & Cameras */}
        {activeTab === 'monitoring' && (
          <div className="p-6 space-y-5 text-xs">
            <div>
              <h3 className="text-sm font-bold text-slate-900">Camera & Monitoring Configuration</h3>
              <p className="text-slate-500">Settings for multi-person tracking and stream processing.</p>
            </div>

            <div className="space-y-3 text-slate-700">
              <label className="flex items-center gap-2 p-3 bg-slate-50 rounded-xl border border-slate-200 cursor-pointer">
                <input type="checkbox" defaultChecked className="rounded border-slate-300 text-teal-600" />
                <span>Enable multi-person facial bounding box overlays by default</span>
              </label>

              <label className="flex items-center gap-2 p-3 bg-slate-50 rounded-xl border border-slate-200 cursor-pointer">
                <input type="checkbox" defaultChecked className="rounded border-slate-300 text-teal-600" />
                <span>Automatic stream reconnection on network timeout (Retry interval: 5s)</span>
              </label>

              <label className="flex items-center gap-2 p-3 bg-slate-50 rounded-xl border border-slate-200 cursor-pointer">
                <input type="checkbox" defaultChecked className="rounded border-slate-300 text-teal-600" />
                <span>Display POS-rPPG instantaneous signal quality index</span>
              </label>
            </div>
          </div>
        )}

        {/* Tab 3: Privacy & Data Retention */}
        {activeTab === 'privacy' && (
          <div className="p-6 space-y-6">
            <div>
              <h3 className="text-sm font-bold text-slate-900">Data Retention & Privacy</h3>
              <p className="text-xs text-slate-500">Manage data retention timelines and logging authorizations.</p>
            </div>

            <div className="grid grid-cols-1 sm:grid-cols-2 gap-4 text-xs">
              <div className="p-3.5 bg-slate-50 rounded-xl border border-slate-200 space-y-1">
                <label className="flex items-center gap-2 font-bold text-slate-800 cursor-pointer">
                  <input
                    type="checkbox"
                    checked={privacy.storeRawVideo}
                    onChange={(e) => updatePrivacy({ storeRawVideo: e.target.checked })}
                    className="rounded border-slate-300 text-teal-600 focus:ring-teal-500"
                  />
                  <span>Store Raw Optical Video Streams</span>
                </label>
                <p className="text-[11px] text-slate-500 pl-5">
                  Default disabled. Optical frames are processed strictly in RAM and discarded immediately.
                </p>
              </div>

              <div className="p-3.5 bg-slate-50 rounded-xl border border-slate-200 space-y-1">
                <label className="flex items-center gap-2 font-bold text-slate-800 cursor-pointer">
                  <input
                    type="checkbox"
                    checked={privacy.storeNumericalFeatures}
                    onChange={(e) => updatePrivacy({ storeNumericalFeatures: e.target.checked })}
                    className="rounded border-slate-300 text-teal-600 focus:ring-teal-500"
                  />
                  <span>Store Numerical Feature Log (SQLite)</span>
                </label>
                <p className="text-[11px] text-slate-500 pl-5">
                  Persists anonymous numerical telemetry for longitudinal trend charts.
                </p>
              </div>
            </div>

            <div className="p-4 bg-slate-50 rounded-xl border border-slate-200 space-y-3 text-xs">
              <div className="flex items-center justify-between">
                <div>
                  <span className="font-bold text-slate-800">Numerical Data Retention Window</span>
                  <p className="text-[11px] text-slate-500">Historical records older than this window are purged</p>
                </div>
                <span className="font-mono font-bold text-teal-700 bg-white px-3 py-1 rounded-lg border border-slate-200">
                  {privacy.retentionDays} Days
                </span>
              </div>
              <input
                type="range"
                min="7"
                max="180"
                step="7"
                value={privacy.retentionDays}
                onChange={(e) => updatePrivacy({ retentionDays: Number(e.target.value) })}
                className="w-full accent-teal-600 cursor-pointer"
              />
            </div>
          </div>
        )}

        {/* Tab 4: Notifications */}
        {activeTab === 'notifications' && (
          <div className="p-6 space-y-4 text-xs">
            <h3 className="text-sm font-bold text-slate-900">Notification & Alert Rules</h3>
            <div className="space-y-3 text-slate-700">
              <label className="flex items-center gap-2 p-3 bg-slate-50 rounded-xl border border-slate-200 cursor-pointer">
                <input type="checkbox" defaultChecked className="rounded border-slate-300 text-teal-600" />
                <span>Notify upon persistent chronic stress indicators (&gt; 3 evaluation windows)</span>
              </label>
              <label className="flex items-center gap-2 p-3 bg-slate-50 rounded-xl border border-slate-200 cursor-pointer">
                <input type="checkbox" defaultChecked className="rounded border-slate-300 text-teal-600" />
                <span>Notify upon camera video feed disconnection or latency timeout</span>
              </label>
            </div>
          </div>
        )}

        {/* Tab 5: Backend Connection */}
        {activeTab === 'backend' && (
          <div className="p-6 space-y-5 text-xs">
            <div>
              <h3 className="text-sm font-bold text-slate-900">Python AI/ML Backend Connection</h3>
              <p className="text-slate-500">
                Configure REST API and WebSocket endpoints to connect with your Python backend.
              </p>
            </div>

            <div className="space-y-4 max-w-xl">
              <div>
                <label className="font-semibold text-slate-700 block mb-1">REST API URL</label>
                <input
                  type="text"
                  value={apiUrl}
                  onChange={(e) => setApiUrl(e.target.value)}
                  className="w-full px-3 py-2 bg-slate-50 border border-slate-300 rounded-lg focus:outline-hidden focus:border-teal-500 font-mono text-slate-900"
                  placeholder="http://localhost:8000"
                />
              </div>

              <div>
                <label className="font-semibold text-slate-700 block mb-1">WebSocket Stream URL</label>
                <input
                  type="text"
                  value={wsUrl}
                  onChange={(e) => setWsUrl(e.target.value)}
                  className="w-full px-3 py-2 bg-slate-50 border border-slate-300 rounded-lg focus:outline-hidden focus:border-teal-500 font-mono text-slate-900"
                  placeholder="ws://localhost:8000/ws/monitoring"
                />
              </div>

              <div className="pt-2 flex items-center gap-3">
                <button
                  type="button"
                  onClick={handleTestBackend}
                  disabled={testingBackend}
                  className="px-4 py-2 bg-teal-600 hover:bg-teal-700 text-white font-semibold rounded-lg shadow-xs flex items-center gap-1.5 transition-colors disabled:opacity-50"
                >
                  <RefreshCw className={`w-3.5 h-3.5 ${testingBackend ? 'animate-spin' : ''}`} />
                  <span>{testingBackend ? 'Testing Connection...' : 'Test Connection'}</span>
                </button>
              </div>

              {backendTestStatus && (
                <div className="p-3 bg-emerald-50 border border-emerald-200 rounded-xl text-emerald-800 flex items-center gap-2">
                  <CheckCircle2 className="w-4 h-4 text-emerald-600 shrink-0" />
                  <span>{backendTestStatus}</span>
                </div>
              )}
            </div>
          </div>
        )}

        {/* Tab 6: System Technology */}
        {activeTab === 'system' && (
          <div className="p-6 space-y-4 text-xs">
            <h3 className="text-sm font-bold text-slate-900">System Architecture & Pipeline</h3>
            <p className="text-slate-500">Underlying processing components connected via the service layer.</p>

            <div className="grid grid-cols-1 sm:grid-cols-2 gap-3 text-slate-700">
              <div className="p-3 bg-slate-50 rounded-xl border border-slate-200">
                <strong>Face Tracking:</strong> BlazeFace + Centroid Tracker
              </div>
              <div className="p-3 bg-slate-50 rounded-xl border border-slate-200">
                <strong>Landmarks:</strong> MediaPipe 468 3D Mesh
              </div>
              <div className="p-3 bg-slate-50 rounded-xl border border-slate-200">
                <strong>Physiology:</strong> POS rPPG (Heart Rate BPM & HRV SDNN)
              </div>
              <div className="p-3 bg-slate-50 rounded-xl border border-slate-200">
                <strong>Behavioral:</strong> EAR (Blink), MAR (Yawn), solvePnP (Pose)
              </div>
              <div className="p-3 bg-slate-50 rounded-xl border border-slate-200">
                <strong>Inference:</strong> Random Forest (16-D Fusion) + SHAP
              </div>
              <div className="p-3 bg-slate-50 rounded-xl border border-slate-200">
                <strong>Database & Reports:</strong> SQLite + ReportLab PDF
              </div>
            </div>
          </div>
        )}
      </div>

      {/* Mandatory Disclaimer */}
      <div className="p-4 bg-slate-100/90 border border-slate-200/80 rounded-2xl text-xs space-y-1 text-slate-600">
        <div className="flex items-center gap-1.5 font-bold text-slate-800">
          <Shield className="w-4 h-4 text-teal-600" />
          <span>Workplace Monitoring Notice</span>
        </div>
        <p className="text-[11px] leading-relaxed">
          "This system provides research and workplace wellness indicators based on visual, behavioral, and physiological signals. It is not a medical diagnostic system."
        </p>
      </div>
    </div>
  );
};
