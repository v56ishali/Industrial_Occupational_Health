import React, { useState, useEffect } from 'react';
import {
  Menu,
  Search,
  Building2,
  Wifi,
  WifiOff,
  Bell,
  Radio,
  Clock,
  User,
  Shield
} from 'lucide-react';
import { useMonitoring } from '../../context/MonitoringContext';
import { useSettings } from '../../context/SettingsContext';
import { useNavigate } from 'react-router-dom';

interface TopHeaderProps {
  onOpenMobile: () => void;
}

export const TopHeader: React.FC<TopHeaderProps> = ({ onOpenMobile }) => {
  const { stats, alerts, isConnected, isMockMode, isStreamPaused, toggleStreamPause } = useMonitoring();
  const { orgName, activeBuilding, setActiveBuilding } = useSettings();
  const navigate = useNavigate();

  const [currentTime, setCurrentTime] = useState(new Date());
  const [showNotifications, setShowNotifications] = useState(false);
  const [searchQuery, setSearchQuery] = useState('');

  useEffect(() => {
    const timer = setInterval(() => setCurrentTime(new Date()), 1000);
    return () => clearInterval(timer);
  }, []);

  const handleSearchSubmit = (e: React.FormEvent) => {
    e.preventDefault();
    if (searchQuery.trim()) {
      navigate(`/monitoring?search=${encodeURIComponent(searchQuery.trim())}`);
    }
  };

  return (
    <header className="sticky top-0 z-30 h-16 bg-white border-b border-slate-200/80 px-4 sm:px-6 flex items-center justify-between gap-4 shadow-xs">
      {/* Left: Mobile Menu & Office Selector */}
      <div className="flex items-center gap-3">
        <button
          onClick={onOpenMobile}
          className="p-2 -ml-2 text-slate-600 hover:text-slate-900 hover:bg-slate-100 rounded-lg lg:hidden"
        >
          <Menu className="w-5 h-5" />
        </button>

        {/* Facility Selector */}
        <div className="hidden sm:flex items-center gap-2 px-3 py-1.5 bg-slate-50 border border-slate-200 rounded-lg text-xs font-medium text-slate-700">
          <Building2 className="w-4 h-4 text-teal-600 shrink-0" />
          <span className="font-semibold text-slate-900 truncate max-w-[120px] md:max-w-[160px]">{orgName}</span>
          <span className="text-slate-300">/</span>
          <select
            value={activeBuilding}
            onChange={(e) => setActiveBuilding(e.target.value)}
            className="bg-transparent border-none text-xs font-normal text-slate-600 focus:outline-hidden cursor-pointer"
          >
            <option value="Building A (Main Office)">Building A (Main Office)</option>
            <option value="Building B (R&D Center)">Building B (R&D Center)</option>
          </select>
        </div>
      </div>

      {/* Center: Search */}
      <div className="flex-1 max-w-md hidden md:block">
        <form onSubmit={handleSearchSubmit} className="relative">
          <Search className="absolute left-3 top-1/2 -translate-y-1/2 w-4 h-4 text-slate-400" />
          <input
            type="text"
            placeholder="Search camera, person ID (e.g. ID-03), or zone..."
            value={searchQuery}
            onChange={(e) => setSearchQuery(e.target.value)}
            className="w-full pl-9 pr-4 py-1.5 text-xs bg-slate-50 border border-slate-200 rounded-lg focus:outline-hidden focus:bg-white focus:border-teal-500 text-slate-900 placeholder:text-slate-400 transition-all"
          />
        </form>
      </div>

      {/* Right Controls */}
      <div className="flex items-center gap-2 sm:gap-3">
        {/* Monitoring Status Badge */}
        <button
          onClick={toggleStreamPause}
          className={`inline-flex items-center gap-1.5 px-2.5 py-1 rounded-full text-xs font-medium border transition-colors ${
            isStreamPaused
              ? 'bg-amber-50 text-amber-800 border-amber-200'
              : 'bg-emerald-50 text-emerald-800 border-emerald-200'
          }`}
          title="Click to pause or resume live telemetry"
        >
          <Radio className={`w-3.5 h-3.5 ${isStreamPaused ? 'text-amber-600' : 'text-emerald-600 animate-pulse'}`} />
          <span className="hidden sm:inline">{isStreamPaused ? 'Paused' : 'Monitoring Active'}</span>
        </button>

        {/* Digital Time */}
        <div className="hidden xl:flex items-center gap-1 text-xs text-slate-500 font-mono">
          <Clock className="w-3.5 h-3.5 text-slate-400" />
          <span>{currentTime.toLocaleTimeString([], { hour: '2-digit', minute: '2-digit', second: '2-digit' })}</span>
        </div>

        {/* Notifications Bell */}
        <div className="relative">
          <button
            onClick={() => setShowNotifications(!showNotifications)}
            className="p-2 text-slate-600 hover:text-slate-900 hover:bg-slate-100 rounded-lg relative transition-colors"
            title="Recent Alerts"
          >
            <Bell className="w-4 h-4" />
            {stats.activeAlertsCount > 0 && (
              <span className="absolute top-1 right-1 w-2 h-2 rounded-full bg-rose-500 ring-2 ring-white animate-pulse" />
            )}
          </button>

          {/* Notifications Dropdown */}
          {showNotifications && (
            <div className="absolute right-0 mt-2 w-80 sm:w-96 bg-white rounded-xl shadow-xl border border-slate-200 py-3 z-50 animate-in fade-in zoom-in-95 duration-100">
              <div className="px-4 pb-2 border-b border-slate-100 flex items-center justify-between">
                <span className="text-xs font-bold text-slate-900">Recent Alerts</span>
                <span className="text-[10px] font-semibold px-2 py-0.5 rounded-full bg-rose-50 text-rose-700">
                  {stats.activeAlertsCount} active
                </span>
              </div>

              <div className="max-h-72 overflow-y-auto px-2 py-2 divide-y divide-slate-50 space-y-1">
                {alerts.slice(0, 4).map((alert) => (
                  <div key={alert.id} className="p-2.5 rounded-lg hover:bg-slate-50 transition-colors text-xs">
                    <div className="flex items-center justify-between mb-1">
                      <span className="font-semibold text-slate-800">{alert.type}</span>
                      <span className="text-[10px] text-slate-400">{alert.timestamp}</span>
                    </div>
                    <p className="text-slate-600 text-[11px] line-clamp-2">{alert.description}</p>
                    <div className="mt-1.5 flex items-center justify-between text-[10px] text-slate-500">
                      <span className="font-mono bg-slate-100 px-1.5 py-0.5 rounded">{alert.anonymousId || alert.cameraId}</span>
                      <span>{alert.cameraName}</span>
                    </div>
                  </div>
                ))}
              </div>

              <div className="px-4 pt-2 border-t border-slate-100">
                <button
                  onClick={() => {
                    setShowNotifications(false);
                    navigate('/alerts');
                  }}
                  className="text-xs font-semibold text-teal-600 hover:text-teal-700 block w-full text-left"
                >
                  Open Alert Center →
                </button>
              </div>
            </div>
          )}
        </div>

        {/* User Profile Pill */}
        <div className="flex items-center gap-2 px-2.5 py-1 bg-slate-100 rounded-lg text-xs font-semibold text-slate-700 border border-slate-200">
          <User className="w-3.5 h-3.5 text-slate-500" />
          <span className="hidden sm:inline">Administrator</span>
        </div>
      </div>
    </header>
  );
};
