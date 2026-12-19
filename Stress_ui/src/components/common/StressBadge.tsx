import React from 'react';
import { StressLevel } from '../../types';

interface StressBadgeProps {
  level: StressLevel;
  score?: number;
  size?: 'sm' | 'md' | 'lg';
  showLabel?: boolean;
  showScore?: boolean;
}

export const StressBadge: React.FC<StressBadgeProps> = ({
  level,
  score,
  size = 'md',
  showLabel = true,
  showScore = true,
}) => {
  const getBadgeConfig = () => {
    switch (level) {
      case 'normal':
        return {
          label: 'Normal Indicator',
          dotBg: 'bg-emerald-500',
          containerBg: 'bg-emerald-50 text-emerald-800 border-emerald-200/60',
          scoreText: 'text-emerald-700 font-semibold',
        };
      case 'acute':
        return {
          label: 'Acute Indicator',
          dotBg: 'bg-amber-500',
          containerBg: 'bg-amber-50 text-amber-900 border-amber-200/70',
          scoreText: 'text-amber-800 font-semibold',
        };
      case 'chronic':
        return {
          label: 'Persistent/Chronic Indicator',
          dotBg: 'bg-rose-500',
          containerBg: 'bg-rose-50 text-rose-900 border-rose-200/80',
          scoreText: 'text-rose-800 font-semibold',
        };
      default:
        return {
          label: 'Baseline',
          dotBg: 'bg-slate-400',
          containerBg: 'bg-slate-100 text-slate-700 border-slate-200',
          scoreText: 'text-slate-600',
        };
    }
  };

  const config = getBadgeConfig();

  const sizeStyles = {
    sm: 'text-xs px-2 py-0.5 gap-1.5',
    md: 'text-xs px-2.5 py-1 gap-2',
    lg: 'text-sm px-3 py-1.5 gap-2.5',
  };

  return (
    <span
      className={`inline-flex items-center rounded-full border font-medium ${sizeStyles[size]} ${config.containerBg}`}
    >
      <span className={`w-1.5 h-1.5 rounded-full ${config.dotBg} animate-calm-pulse`} />
      {showLabel && <span>{config.label}</span>}
      {showScore && score !== undefined && (
        <span className={`border-l border-current/20 pl-1.5 ${config.scoreText}`}>
          {score.toFixed(1)}
        </span>
      )}
    </span>
  );
};
