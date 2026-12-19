import React, { useState } from 'react';
import { CameraStream, OfficeZone, StressLevel } from '../../types';
import { Camera, Users, Radio, Eye, AlertTriangle } from 'lucide-react';
import { StressBadge } from '../common/StressBadge';

interface FloorPlanMapProps {
  cameras: CameraStream[];
  zones: OfficeZone[];
  selectedCameraId: string | null;
  onSelectCamera: (cam: CameraStream) => void;
  showCoverage?: boolean;
}

export const FloorPlanMap: React.FC<FloorPlanMapProps> = ({
  cameras,
  zones,
  selectedCameraId,
  onSelectCamera,
  showCoverage = true,
}) => {
  const [hoveredZone, setHoveredZone] = useState<OfficeZone | null>(null);
  const [hoveredCamera, setHoveredCamera] = useState<CameraStream | null>(null);

  const getZoneFillColor = (level: StressLevel) => {
    switch (level) {
      case 'chronic':
        return 'fill-rose-50/70 stroke-rose-300';
      case 'acute':
        return 'fill-amber-50/70 stroke-amber-300';
      default:
        return 'fill-emerald-50/50 stroke-emerald-200';
    }
  };

  return (
    <div className="relative w-full bg-slate-900 rounded-2xl border border-slate-800 p-4 sm:p-6 overflow-hidden select-none">
      {/* Map Header Status */}
      <div className="flex flex-wrap items-center justify-between gap-3 mb-4 text-xs">
        <div className="flex items-center gap-2">
          <span className="font-semibold text-white">Floor 2 — Enterprise R&D & Operations</span>
          <span className="text-slate-400 font-mono text-[11px] bg-slate-800 px-2 py-0.5 rounded">
            Scale: 1:100 Architect Blueprint
          </span>
        </div>

        {/* Legend */}
        <div className="flex items-center gap-3 text-[11px] text-slate-300">
          <div className="flex items-center gap-1.5">
            <span className="w-2.5 h-2.5 rounded-full bg-emerald-500" />
            <span>Normal Zone</span>
          </div>
          <div className="flex items-center gap-1.5">
            <span className="w-2.5 h-2.5 rounded-full bg-amber-500" />
            <span>Acute Zone</span>
          </div>
          <div className="flex items-center gap-1.5">
            <span className="w-2.5 h-2.5 rounded-full bg-teal-400" />
            <span>Active Camera</span>
          </div>
        </div>
      </div>

      {/* Interactive SVG Floor Map */}
      <div className="relative w-full aspect-[16/10] max-h-[500px] bg-slate-950/80 rounded-xl border border-slate-800/80 overflow-hidden flex items-center justify-center">
        {/* Subtle Blueprint Grid */}
        <div
          className="absolute inset-0 opacity-15"
          style={{
            backgroundImage: 'linear-gradient(#0d9488 1px, transparent 1px), linear-gradient(90deg, #0d9488 1px, transparent 1px)',
            backgroundSize: '32px 32px',
          }}
        />

        <svg
          viewBox="0 0 900 560"
          className="w-full h-full object-contain"
          preserveAspectRatio="xMidYMid meet"
        >
          {/* Defs: Coverage cone gradients */}
          <defs>
            <radialGradient id="camCone" cx="0%" cy="0%" r="100%">
              <stop offset="0%" stopColor="#14b8a6" stopOpacity="0.4" />
              <stop offset="100%" stopColor="#14b8a6" stopOpacity="0.0" />
            </radialGradient>
          </defs>

          {/* Zones Architecture */}
          {zones.map((zone) => {
            const isHovered = hoveredZone?.id === zone.id;
            return (
              <g
                key={zone.id}
                onMouseEnter={() => setHoveredZone(zone)}
                onMouseLeave={() => setHoveredZone(null)}
                className="cursor-pointer transition-all duration-200"
              >
                <rect
                  x={zone.bounds.x}
                  y={zone.bounds.y}
                  width={zone.bounds.width}
                  height={zone.bounds.height}
                  rx="12"
                  className={`${getZoneFillColor(zone.dominantStressLevel)} stroke-1.5 transition-all ${
                    isHovered ? 'stroke-teal-400 stroke-2 fill-slate-800/80' : ''
                  }`}
                />
                <text
                  x={zone.bounds.x + 14}
                  y={zone.bounds.y + 24}
                  className="fill-slate-200 text-[12px] font-semibold"
                >
                  {zone.name}
                </text>
                <text
                  x={zone.bounds.x + 14}
                  y={zone.bounds.y + 42}
                  className="fill-slate-400 text-[10px] font-mono"
                >
                  {zone.peopleCount} Monitored • {zone.activeCameras} Cam
                </text>
              </g>
            );
          })}

          {/* Camera Cones & Icons */}
          {cameras.map((cam) => {
            if (!cam.coordinates) return null;
            const isSelected = selectedCameraId === cam.id;
            const isOnline = cam.status === 'online';
            const cx = cam.coordinates.x;
            const cy = cam.coordinates.y;

            return (
              <g
                key={cam.id}
                onClick={() => onSelectCamera(cam)}
                onMouseEnter={() => setHoveredCamera(cam)}
                onMouseLeave={() => setHoveredCamera(null)}
                className="cursor-pointer group"
              >
                {/* Camera Coverage Cone */}
                {showCoverage && isOnline && (
                  <path
                    d={`M ${cx} ${cy} L ${cx + 100} ${cy - 40} A 110 110 0 0 1 ${cx + 100} ${cy + 40} Z`}
                    fill="url(#camCone)"
                    className="pointer-events-none transition-opacity duration-300"
                  />
                )}

                {/* Pulsing ring if online */}
                {isOnline && (
                  <circle
                    cx={cx}
                    cy={cy}
                    r="14"
                    className="fill-teal-500/20 stroke-teal-400/40 stroke-1 animate-ping"
                  />
                )}

                {/* Marker Center */}
                <circle
                  cx={cx}
                  cy={cy}
                  r="12"
                  className={`${
                    isSelected
                      ? 'fill-teal-500 stroke-white stroke-2'
                      : isOnline
                      ? 'fill-slate-900 stroke-teal-400 stroke-2'
                      : 'fill-slate-800 stroke-slate-600 stroke-1.5'
                  } transition-all duration-150`}
                />

                {/* Camera Label */}
                <text
                  x={cx}
                  y={cy + 22}
                  textAnchor="middle"
                  className="fill-slate-300 text-[9px] font-mono font-semibold"
                >
                  {cam.id}
                </text>
              </g>
            );
          })}
        </svg>
      </div>

      {/* Floating Hover Card Detail */}
      {hoveredCamera && (
        <div className="absolute bottom-6 left-6 z-20 bg-slate-900/95 border border-slate-700 text-white p-3 rounded-xl shadow-2xl backdrop-blur-sm text-xs space-y-1 animate-in fade-in duration-100">
          <div className="flex items-center gap-2 font-bold">
            <Camera className="w-3.5 h-3.5 text-teal-400" />
            <span>{hoveredCamera.name}</span>
          </div>
          <div className="text-slate-400 text-[11px]">{hoveredCamera.location}</div>
          <div className="flex items-center gap-3 pt-1 text-[10px] font-mono text-slate-300 border-t border-slate-800">
            <span>Status: <strong className={hoveredCamera.status === 'online' ? 'text-emerald-400' : 'text-slate-500'}>{hoveredCamera.status.toUpperCase()}</strong></span>
            <span>FPS: {hoveredCamera.fps}</span>
            <span>Subjects: {hoveredCamera.peopleCount}</span>
          </div>
        </div>
      )}
    </div>
  );
};
