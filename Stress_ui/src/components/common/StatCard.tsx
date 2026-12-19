import React from 'react';
import { LucideIcon } from 'lucide-react';

interface StatCardProps {
  title: string;
  value: string | number;
  subtitle?: string;
  icon: LucideIcon;
  trend?: {
    value: string;
    isPositive?: boolean;
    isNeutral?: boolean;
  };
  accentColor?: 'teal' | 'emerald' | 'amber' | 'rose' | 'indigo' | 'slate';
  onClick?: () => void;
}

export const StatCard: React.FC<StatCardProps> = ({
  title,
  value,
  subtitle,
  icon: Icon,
  trend,
  accentColor = 'teal',
  onClick,
}) => {
  const colorMap = {
    teal: {
      bg: 'bg-teal-50/70',
      text: 'text-teal-700',
      border: 'hover:border-teal-300',
      iconBg: 'bg-teal-100/80 text-teal-800',
    },
    emerald: {
      bg: 'bg-emerald-50/70',
      text: 'text-emerald-700',
      border: 'hover:border-emerald-300',
      iconBg: 'bg-emerald-100/80 text-emerald-800',
    },
    amber: {
      bg: 'bg-amber-50/70',
      text: 'text-amber-800',
      border: 'hover:border-amber-300',
      iconBg: 'bg-amber-100/80 text-amber-800',
    },
    rose: {
      bg: 'bg-rose-50/70',
      text: 'text-rose-800',
      border: 'hover:border-rose-300',
      iconBg: 'bg-rose-100/80 text-rose-800',
    },
    indigo: {
      bg: 'bg-indigo-50/70',
      text: 'text-indigo-700',
      border: 'hover:border-indigo-300',
      iconBg: 'bg-indigo-100/80 text-indigo-800',
    },
    slate: {
      bg: 'bg-slate-50',
      text: 'text-slate-700',
      border: 'hover:border-slate-300',
      iconBg: 'bg-slate-100 text-slate-800',
    },
  };

  const currentTheme = colorMap[accentColor];

  return (
    <div
      onClick={onClick}
      className={`bg-white rounded-xl border border-slate-200/80 p-4 sm:p-5 shadow-sm transition-all duration-200 ${
        onClick ? 'cursor-pointer hover:shadow-md ' + currentTheme.border : ''
      }`}
    >
      <div className="flex items-center justify-between">
        <span className="text-xs font-medium uppercase tracking-wider text-slate-500">{title}</span>
        <div className={`p-2.5 rounded-lg ${currentTheme.iconBg}`}>
          <Icon className="w-4 h-4" />
        </div>
      </div>

      <div className="mt-2.5 flex items-baseline justify-between">
        <div className="text-2xl sm:text-3xl font-bold tracking-tight text-slate-900">{value}</div>
        {trend && (
          <span
            className={`text-xs font-medium px-2 py-0.5 rounded-full ${
              trend.isNeutral
                ? 'bg-slate-100 text-slate-600'
                : trend.isPositive
                ? 'bg-emerald-50 text-emerald-700'
                : 'bg-rose-50 text-rose-700'
            }`}
          >
            {trend.value}
          </span>
        )}
      </div>

      {subtitle && <p className="mt-1.5 text-xs text-slate-500 font-normal leading-relaxed">{subtitle}</p>}
    </div>
  );
};
