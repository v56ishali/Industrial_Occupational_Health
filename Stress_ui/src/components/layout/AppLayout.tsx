import React, { useState } from 'react';
import { Outlet } from 'react-router-dom';
import { Sidebar } from './Sidebar';
import { TopHeader } from './TopHeader';
import { DisclaimerBanner } from './DisclaimerBanner';
import { PersonDetailDrawer } from '../monitoring/PersonDetailDrawer';
import { WellnessAssistant } from '../common/WellnessAssistant';

export const AppLayout: React.FC = () => {
  const [collapsed, setCollapsed] = useState(false);
  const [mobileOpen, setMobileOpen] = useState(false);

  return (
    <div className="min-h-screen bg-slate-50 flex flex-col antialiased text-slate-900">
      {/* Sidebar */}
      <Sidebar
        collapsed={collapsed}
        onToggle={() => setCollapsed(!collapsed)}
        mobileOpen={mobileOpen}
        onCloseMobile={() => setMobileOpen(false)}
      />

      {/* Main Wrapper */}
      <div
        className={`flex-1 flex flex-col transition-all duration-200 ease-in-out ${
          collapsed ? 'lg:pl-20' : 'lg:pl-60'
        }`}
      >
        {/* Top Header */}
        <TopHeader onOpenMobile={() => setMobileOpen(true)} />

        {/* Dynamic Route Content */}
        <main className="flex-1 p-4 sm:p-6 lg:p-8 max-w-7xl w-full mx-auto">
          <Outlet />
        </main>
      </div>

      {/* Global Slide-Over Person Detail Drawer */}
      <PersonDetailDrawer />

      {/* Floating Wellness AI Assistant Widget */}
      <WellnessAssistant />
    </div>
  );
};
