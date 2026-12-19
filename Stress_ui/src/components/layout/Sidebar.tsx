import React from 'react';
import { NavLink } from 'react-router-dom';
import {
  LayoutDashboard,
  Video,
  MapPin,
  LineChart,
  Bell,
  FileText,
  Camera,
  Settings,
  Activity,
  ChevronLeft,
  ChevronRight,
  Shield,
  LogOut
} from 'lucide-react';
import { useMonitoring } from '../../context/MonitoringContext';
import { useAuth } from '../../context/AuthContext';

interface SidebarProps {
  collapsed: boolean;
  onToggle: () => void;
  mobileOpen: boolean;
  onCloseMobile: () => void;
}

export const Sidebar: React.FC<SidebarProps> = ({
  collapsed,
  onToggle,
  mobileOpen,
  onCloseMobile,
}) => {
  const { stats } = useMonitoring();
  const { logout } = useAuth();

  // Exactly 8 core enterprise pages
  const navItems = [
    { name: 'Overview', to: '/', icon: LayoutDashboard, exact: true },
    { name: 'Live Monitoring', to: '/monitoring', icon: Video, badge: `${stats.onlineCameras} live` },
    { name: 'Office Map', to: '/map', icon: MapPin },
    { name: 'Analytics', to: '/analytics', icon: LineChart },
    { name: 'Alerts', to: '/alerts', icon: Bell, badge: stats.activeAlertsCount ? `${stats.activeAlertsCount}` : undefined, badgeColor: 'bg-rose-500 text-white' },
    { name: 'Reports', to: '/reports', icon: FileText },
    { name: 'Cameras', to: '/cameras', icon: Camera, badge: `${stats.totalCameras}` },
    { name: 'Settings', to: '/settings', icon: Settings },
  ];

  return (
    <>
      {/* Mobile Backdrop */}
      {mobileOpen && (
        <div
          onClick={onCloseMobile}
          className="fixed inset-0 bg-slate-900/50 z-40 lg:hidden backdrop-blur-xs"
        />
      )}

      {/* Sidebar Shell */}
      <aside
        className={`fixed top-0 bottom-0 left-0 z-50 bg-slate-900 text-slate-300 flex flex-col border-r border-slate-800 transition-all duration-200 ease-in-out ${
          collapsed ? 'w-20' : 'w-60'
        } ${mobileOpen ? 'translate-x-0' : '-translate-x-full lg:translate-x-0'}`}
      >
        {/* Clean Text Branding Header */}
        <div className="h-16 flex items-center justify-between px-4 border-b border-slate-800/90 bg-slate-950/50">
          <div className="flex items-center gap-2.5 overflow-hidden">
            <div className="w-8 h-8 rounded-lg bg-teal-600 flex items-center justify-center text-white font-bold text-sm shrink-0">
              <Activity className="w-4 h-4" />
            </div>
            {!collapsed && (
              <div className="flex flex-col min-w-0">
                <span className="font-bold text-sm text-white tracking-tight truncate">AuraPulse</span>
                <span className="text-[10px] text-slate-400 font-medium truncate">Workplace Wellness</span>
              </div>
            )}
          </div>

          <button
            onClick={onToggle}
            className="hidden lg:flex p-1 rounded-md text-slate-400 hover:text-white hover:bg-slate-800/80 transition-colors"
            title={collapsed ? 'Expand sidebar' : 'Collapse sidebar'}
          >
            {collapsed ? <ChevronRight className="w-3.5 h-3.5" /> : <ChevronLeft className="w-3.5 h-3.5" />}
          </button>
        </div>

        {/* Navigation List */}
        <nav className="flex-1 px-3 py-4 overflow-y-auto space-y-1">
          {navItems.map((item) => (
            <NavLink
              key={item.to}
              to={item.to}
              end={item.exact}
              onClick={onCloseMobile}
              className={({ isActive }) =>
                `flex items-center gap-3 px-3 py-2.5 rounded-lg text-xs font-semibold transition-colors group relative ${
                  isActive
                    ? 'bg-teal-600 text-white shadow-xs'
                    : 'text-slate-300 hover:text-white hover:bg-slate-800/80'
                } ${collapsed ? 'justify-center px-2' : ''}`
              }
              title={collapsed ? item.name : undefined}
            >
              <item.icon className="w-4 h-4 shrink-0" />

              {!collapsed && <span className="flex-1 truncate">{item.name}</span>}

              {!collapsed && item.badge && (
                <span
                  className={`text-[10px] font-bold px-1.5 py-0.2 rounded-full ${
                    item.badgeColor || 'bg-slate-800 text-slate-300'
                  }`}
                >
                  {item.badge}
                </span>
              )}

              {collapsed && item.badge && (
                <span className="absolute top-1.5 right-2 w-2 h-2 rounded-full bg-rose-500 ring-2 ring-slate-900" />
              )}
            </NavLink>
          ))}
        </nav>

        {/* Generic Workspace Admin Footer */}
        <div className="p-3 border-t border-slate-800/90 bg-slate-950/50">
          <div className="flex items-center justify-between gap-2">
            <div className="flex items-center gap-2.5 overflow-hidden">
              <div className="w-7 h-7 rounded-lg bg-slate-800 text-slate-300 font-semibold text-xs flex items-center justify-center shrink-0">
                <Shield className="w-3.5 h-3.5 text-teal-400" />
              </div>
              {!collapsed && (
                <div className="flex flex-col min-w-0">
                  <span className="text-xs font-semibold text-white truncate">Workspace Admin</span>
                  <span className="text-[10px] text-slate-400 truncate">Office Monitoring</span>
                </div>
              )}
            </div>

            {!collapsed && (
              <button
                onClick={logout}
                className="p-1.5 text-slate-400 hover:text-rose-400 hover:bg-slate-800 rounded-lg transition-colors"
                title="Sign out"
              >
                <LogOut className="w-4 h-4" />
              </button>
            )}
          </div>
        </div>
      </aside>
    </>
  );
};
