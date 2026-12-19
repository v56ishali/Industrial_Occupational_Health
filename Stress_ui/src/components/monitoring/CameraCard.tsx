import React, { useState } from 'react';
import {
  Maximize2,
  Minimize2,
  Video,
  VideoOff,
  Signal,
  Users,
  Eye,
  Activity,
  Heart,
  ChevronRight,
  Sparkles
} from 'lucide-react';
import { CameraStream, DetectedPerson, StressLevel } from '../../types';
import { StressBadge } from '../common/StressBadge';
import { useMonitoring } from '../../context/MonitoringContext';

interface CameraCardProps {
  camera: CameraStream;
  isDetailed?: boolean;
}

export const CameraCard: React.FC<CameraCardProps> = ({ camera, isDetailed = false }) => {
  const { openPersonDrawer } = useMonitoring();
  const [isFullScreen, setIsFullScreen] = useState(false);
  const [showBoundingBoxes, setShowBoundingBoxes] = useState(true);

  const isOnline = camera.status === 'online';
  const people = camera.people || [];

  const getPersonBoxBorder = (level: StressLevel) => {
    switch (level) {
      case 'chronic':
        return 'border-rose-400 bg-rose-950/20 text-rose-300';
      case 'acute':
        return 'border-amber-400 bg-amber-950/20 text-amber-300';
      default:
        return 'border-emerald-400 bg-emerald-950/20 text-emerald-300';
    }
  };

  const getPersonPillBg = (level: StressLevel) => {
    switch (level) {
      case 'chronic':
        return 'bg-rose-900/90 text-rose-200 border-rose-500/60';
      case 'acute':
        return 'bg-amber-900/90 text-amber-200 border-amber-500/60';
      default:
        return 'bg-emerald-900/90 text-emerald-200 border-emerald-500/60';
    }
  };

  return (
    <div
      className={`bg-white rounded-xl border border-slate-200/80 shadow-xs overflow-hidden flex flex-col transition-all duration-200 ${
        isFullScreen
          ? 'fixed inset-4 z-50 shadow-2xl max-w-none flex flex-col bg-slate-900 border-slate-700 text-white'
          : 'hover:shadow-md hover:border-slate-300'
      }`}
    >
      {/* Camera Header Bar */}
      <div
        className={`px-3.5 py-2.5 flex items-center justify-between border-b ${
          isFullScreen ? 'bg-slate-950 border-slate-800 text-white' : 'bg-slate-50/70 border-slate-100'
        }`}
      >
        <div className="flex items-center gap-2 min-w-0">
          <span
            className={`w-2 h-2 rounded-full ${
              isOnline ? 'bg-emerald-500 animate-pulse' : 'bg-slate-400'
            }`}
          />
          <div className="flex flex-col min-w-0">
            <span className={`text-xs font-bold truncate ${isFullScreen ? 'text-white' : 'text-slate-900'}`}>
              {camera.name}
            </span>
            <span className="text-[10px] text-slate-500 truncate">{camera.location}</span>
          </div>
        </div>

        <div className="flex items-center gap-2 shrink-0">
          <span className="text-[10px] font-mono px-2 py-0.5 rounded bg-slate-100 text-slate-700 font-semibold border border-slate-200">
            {isOnline ? `${people.length} People` : 'Offline'}
          </span>

          <span className="text-[10px] font-mono text-slate-400 hidden sm:inline">
            {isOnline ? `${camera.fps} FPS` : ''}
          </span>

          <button
            onClick={() => setIsFullScreen(!isFullScreen)}
            className={`p-1 rounded hover:bg-slate-200/60 transition-colors ${
              isFullScreen ? 'text-slate-300 hover:bg-slate-800' : 'text-slate-500'
            }`}
            title={isFullScreen ? 'Exit full screen' : 'Expand full screen'}
          >
            {isFullScreen ? <Minimize2 className="w-3.5 h-3.5" /> : <Maximize2 className="w-3.5 h-3.5" />}
          </button>
        </div>
      </div>

      {/* Multi-Person Video Canvas Feed */}
      <div
        className={`relative bg-slate-950 flex items-center justify-center overflow-hidden select-none ${
          isFullScreen ? 'flex-1 min-h-[460px]' : 'h-52 sm:h-60'
        }`}
      >
        {isOnline ? (
          <>
            {/* Visual Stream Backdrop */}
            <div className="absolute inset-0 bg-radial from-slate-900 via-slate-950 to-black opacity-95" />

            {/* Subtle Spatial Radar Grid */}
            <div
              className="absolute inset-0 opacity-10"
              style={{
                backgroundImage:
                  'radial-gradient(#14b8a6 1px, transparent 1px), radial-gradient(#14b8a6 1px, #020617 1px)',
                backgroundSize: '28px 28px',
              }}
            />

            {/* Subtle Video Stream Scanline */}
            <div className="absolute inset-x-0 h-1 bg-teal-500/20 shadow-[0_0_12px_rgba(20,184,166,0.4)] animate-stream-scan pointer-events-none" />

            {/* Render Multiple Detected People Bounding Boxes */}
            {showBoundingBoxes &&
              people.map((person) => {
                const box = person.boundingBox;
                return (
                  <div
                    key={person.personId}
                    onClick={() => openPersonDrawer(person)}
                    style={{
                      left: `${box.x}%`,
                      top: `${box.y}%`,
                      width: `${box.width}%`,
                      height: `${box.height}%`,
                    }}
                    className={`absolute border border-dashed rounded-lg flex flex-col justify-between p-1 cursor-pointer transition-all hover:scale-105 hover:z-30 hover:border-solid hover:ring-2 hover:ring-teal-400 group ${getPersonBoxBorder(
                      person.stressLevel
                    )}`}
                    title={`Click to inspect ${person.anonymousId} telemetry`}
                  >
                    {/* Top Subject Badge Label */}
                    <div
                      className={`text-[8px] sm:text-[9px] font-mono px-1 py-0.2 rounded border self-start shadow-xs flex items-center gap-1 ${getPersonPillBg(
                        person.stressLevel
                      )}`}
                    >
                      <span className="font-bold">{person.anonymousId}</span>
                      <span>·</span>
                      <span className="capitalize">{person.stressLevel}</span>
                    </div>

                    {/* Bottom Micro Metrics (HR / Score) */}
                    <div className="text-[8px] font-mono text-white/90 bg-slate-900/80 px-1 py-0.2 rounded self-end flex items-center gap-1">
                      <span>{person.heartRate} BPM</span>
                      <span>•</span>
                      <span>{person.stressScore.toFixed(0)}</span>
                    </div>
                  </div>
                );
              })}

            {/* Diagnostics Top Right Overlay */}
            <div className="absolute top-2 right-2 z-20 flex items-center gap-1.5 bg-slate-950/80 px-2 py-0.5 rounded text-[10px] font-mono text-slate-400 border border-slate-800">
              <Signal className="w-3 h-3 text-emerald-400" />
              <span>{camera.latencyMs}ms</span>
            </div>

            {/* Toggle Overlay Box Button */}
            <button
              onClick={() => setShowBoundingBoxes(!showBoundingBoxes)}
              className="absolute bottom-2 left-2 z-20 bg-slate-950/80 hover:bg-slate-900 px-2 py-1 rounded text-[10px] text-teal-300 font-medium border border-teal-900/50 flex items-center gap-1"
            >
              <Eye className="w-2.5 h-2.5" />
              <span>{showBoundingBoxes ? 'Boxes ON' : 'Boxes OFF'}</span>
            </button>
          </>
        ) : (
          <div className="flex flex-col items-center justify-center text-slate-500 text-xs p-4 text-center">
            <VideoOff className="w-8 h-8 mb-2 text-slate-600" />
            <span className="font-semibold text-slate-400">Stream Offline</span>
            <span className="text-[10px] text-slate-600 mt-0.5">Endpoint: {camera.ipAddress}</span>
          </div>
        )}
      </div>

      {/* Multi-Person Bottom Chip Tray */}
      {isOnline && people.length > 0 && (
        <div className={`p-3 space-y-2 border-t border-slate-100 ${isFullScreen ? 'bg-slate-900' : 'bg-white'}`}>
          <div className="flex items-center justify-between text-xs">
            <span className="text-[11px] font-semibold text-slate-600">
              Detected Subjects in Stream ({people.length}):
            </span>
            <span className="text-[10px] text-slate-400">Click any subject to open side drawer</span>
          </div>

          <div className="flex flex-wrap gap-1.5 max-h-24 overflow-y-auto">
            {people.map((person) => (
              <button
                key={person.personId}
                onClick={() => openPersonDrawer(person)}
                className="px-2 py-1 rounded-md text-[11px] font-mono font-medium border border-slate-200 hover:border-teal-400 bg-slate-50 hover:bg-teal-50/60 transition-colors flex items-center gap-1.5 text-slate-800"
              >
                <span
                  className={`w-1.5 h-1.5 rounded-full ${
                    person.stressLevel === 'chronic'
                      ? 'bg-rose-500'
                      : person.stressLevel === 'acute'
                      ? 'bg-amber-500'
                      : 'bg-emerald-500'
                  }`}
                />
                <span className="font-bold">{person.anonymousId}</span>
                <span className="text-slate-400 text-[10px]">{person.stressScore.toFixed(0)}</span>
              </button>
            ))}
          </div>
        </div>
      )}
    </div>
  );
};
