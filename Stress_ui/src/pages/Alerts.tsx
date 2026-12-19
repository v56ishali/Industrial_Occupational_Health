import React, { useState } from 'react';
import {
  Bell,
  CheckCircle2,
  AlertTriangle,
  AlertOctagon,
  VideoOff,
  SignalZero,
  Cpu,
  Search,
  Check,
  Eye,
  Camera,
  ExternalLink,
  Shield
} from 'lucide-react';
import { useMonitoring } from '../context/MonitoringContext';
import { AlertItem } from '../types';

export const Alerts: React.FC = () => {
  const { alerts, allPeople, openPersonDrawer, acknowledgeAlert, resolveAlert } = useMonitoring();

  const [statusFilter, setStatusFilter] = useState<string>('all');
  const [severityFilter, setSeverityFilter] = useState<string>('all');
  const [searchQuery, setSearchQuery] = useState('');

  const filteredAlerts = alerts.filter((alt) => {
    if (statusFilter !== 'all' && alt.status !== statusFilter) return false;
    if (severityFilter !== 'all' && alt.severity !== severityFilter) return false;
    if (
      searchQuery &&
      !alt.anonymousId?.toLowerCase().includes(searchQuery.toLowerCase()) &&
      !alt.type.toLowerCase().includes(searchQuery.toLowerCase()) &&
      !alt.cameraName.toLowerCase().includes(searchQuery.toLowerCase()) &&
      !alt.description.toLowerCase().includes(searchQuery.toLowerCase())
    ) {
      return false;
    }
    return true;
  });

  const getAlertIcon = (type: AlertItem['type']) => {
    switch (type) {
      case 'Persistent stress-related indicator':
        return <AlertOctagon className="w-4 h-4 text-rose-600" />;
      case 'Acute stress-related indicator':
        return <AlertTriangle className="w-4 h-4 text-amber-600" />;
      case 'Camera offline':
        return <VideoOff className="w-4 h-4 text-slate-600" />;
      case 'Poor signal quality':
        return <SignalZero className="w-4 h-4 text-sky-600" />;
      default:
        return <Bell className="w-4 h-4 text-teal-600" />;
    }
  };

  const getSeverityBadge = (sev: AlertItem['severity']) => {
    switch (sev) {
      case 'high':
        return 'bg-rose-50 text-rose-700 border-rose-200';
      case 'medium':
        return 'bg-amber-50 text-amber-800 border-amber-200';
      default:
        return 'bg-slate-100 text-slate-700 border-slate-200';
    }
  };

  const handleInspectPerson = (anonymousId?: string) => {
    if (!anonymousId) return;
    const match = allPeople.find((p) => p.anonymousId === anonymousId);
    if (match) {
      openPersonDrawer(match);
    }
  };

  return (
    <div className="space-y-6">
      {/* Top Banner */}
      <div className="bg-white p-5 rounded-2xl border border-slate-200/80 shadow-xs flex flex-col sm:flex-row sm:items-center justify-between gap-4">
        <div>
          <h1 className="text-xl font-bold tracking-tight text-slate-900 flex items-center gap-2">
            Alerts
            <span className="text-xs font-semibold px-2 py-0.5 rounded-full bg-rose-50 text-rose-700 border border-rose-200">
              {alerts.filter((a) => a.status === 'active').length} Active
            </span>
          </h1>
          <p className="text-xs text-slate-500 mt-0.5">
            Monitoring events and notifications.
          </p>
        </div>

        <div className="flex items-center gap-2 text-xs text-slate-600 bg-slate-50 px-3 py-1.5 rounded-lg border border-slate-200">
          <Shield className="w-4 h-4 text-teal-600 shrink-0" />
          <span>Respectful Workplace Language</span>
        </div>
      </div>

      {/* Filter and Search Bar */}
      <div className="bg-white p-4 rounded-xl border border-slate-200/80 shadow-xs flex flex-wrap items-center justify-between gap-3 text-xs">
        <div className="flex flex-wrap items-center gap-2.5">
          <div className="relative w-56 sm:w-72">
            <Search className="w-3.5 h-3.5 text-slate-400 absolute left-3 top-1/2 -translate-y-1/2" />
            <input
              type="text"
              placeholder="Search alert description or ID..."
              value={searchQuery}
              onChange={(e) => setSearchQuery(e.target.value)}
              className="w-full pl-8 pr-3 py-1.5 text-xs bg-slate-50 border border-slate-200 rounded-lg focus:outline-hidden focus:bg-white focus:border-teal-500"
            />
          </div>

          <select
            value={statusFilter}
            onChange={(e) => setStatusFilter(e.target.value)}
            className="px-2.5 py-1.5 bg-slate-50 border border-slate-200 rounded-lg text-slate-700 focus:outline-hidden focus:bg-white focus:border-teal-500 cursor-pointer"
          >
            <option value="all">All Statuses</option>
            <option value="active">Active (Pending)</option>
            <option value="acknowledged">Acknowledged</option>
            <option value="resolved">Resolved</option>
          </select>

          <select
            value={severityFilter}
            onChange={(e) => setSeverityFilter(e.target.value)}
            className="px-2.5 py-1.5 bg-slate-50 border border-slate-200 rounded-lg text-slate-700 focus:outline-hidden focus:bg-white focus:border-teal-500 cursor-pointer"
          >
            <option value="all">All Priorities</option>
            <option value="high">High Priority</option>
            <option value="medium">Medium Priority</option>
            <option value="low">Low Priority</option>
          </select>
        </div>

        <div className="text-slate-500 font-mono text-[11px]">
          {filteredAlerts.length} Events Logged
        </div>
      </div>

      {/* Alerts Feed */}
      <div className="space-y-3">
        {filteredAlerts.map((alert) => (
          <div
            key={alert.id}
            className={`bg-white rounded-xl border p-4 sm:p-5 shadow-xs transition-all ${
              alert.status === 'active'
                ? 'border-slate-300 ring-1 ring-slate-200/80 hover:shadow-md'
                : 'border-slate-200/60 opacity-80'
            }`}
          >
            <div className="flex flex-col sm:flex-row sm:items-start justify-between gap-3">
              {/* Left Details */}
              <div className="flex items-start gap-3 min-w-0">
                <div className="p-2.5 rounded-xl bg-slate-50 border border-slate-200 shrink-0">
                  {getAlertIcon(alert.type)}
                </div>

                <div className="space-y-1 min-w-0">
                  <div className="flex flex-wrap items-center gap-2">
                    <span className="font-bold text-sm text-slate-900">{alert.type}</span>
                    <span
                      className={`text-[10px] uppercase font-bold px-2 py-0.5 rounded-md border ${getSeverityBadge(
                        alert.severity
                      )}`}
                    >
                      {alert.severity}
                    </span>
                    <span
                      className={`text-[10px] font-semibold px-2 py-0.5 rounded-md ${
                        alert.status === 'active'
                          ? 'bg-rose-50 text-rose-700'
                          : alert.status === 'acknowledged'
                          ? 'bg-amber-50 text-amber-800'
                          : 'bg-emerald-50 text-emerald-800'
                      }`}
                    >
                      {alert.status.toUpperCase()}
                    </span>
                  </div>

                  <p className="text-xs text-slate-600 leading-relaxed max-w-2xl">{alert.description}</p>

                  <div className="flex flex-wrap items-center gap-3 pt-1 text-[11px] text-slate-500 font-mono">
                    <span>Logged: {alert.timestamp}</span>
                    <span>•</span>
                    {alert.anonymousId && (
                      <>
                        <span>Subject: <strong className="text-slate-800">{alert.anonymousId}</strong></span>
                        <span>•</span>
                      </>
                    )}
                    <span>Source: {alert.cameraName}</span>
                    <span>•</span>
                    <span>Zone: {alert.zone}</span>
                  </div>
                </div>
              </div>

              {/* Actions */}
              <div className="flex flex-wrap sm:flex-col items-end gap-2 shrink-0 pt-2 sm:pt-0">
                {alert.anonymousId && (
                  <button
                    onClick={() => handleInspectPerson(alert.anonymousId)}
                    className="px-3 py-1.5 text-teal-600 hover:text-teal-700 hover:bg-teal-50 rounded-lg font-semibold text-xs flex items-center gap-1 transition-colors"
                  >
                    <Eye className="w-3.5 h-3.5" />
                    <span>View Person</span>
                  </button>
                )}

                {alert.status === 'active' && (
                  <button
                    onClick={() => acknowledgeAlert(alert.id)}
                    className="px-3 py-1.5 bg-slate-100 hover:bg-slate-200 text-slate-700 font-semibold rounded-lg text-xs transition-colors flex items-center gap-1"
                  >
                    <Check className="w-3.5 h-3.5" />
                    <span>Acknowledge</span>
                  </button>
                )}

                {alert.status !== 'resolved' && (
                  <button
                    onClick={() => resolveAlert(alert.id)}
                    className="px-3 py-1.5 bg-teal-50 hover:bg-teal-100 text-teal-800 font-semibold rounded-lg text-xs transition-colors flex items-center gap-1"
                  >
                    <CheckCircle2 className="w-3.5 h-3.5 text-teal-600" />
                    <span>Resolve</span>
                  </button>
                )}
              </div>
            </div>
          </div>
        ))}
      </div>
    </div>
  );
};
