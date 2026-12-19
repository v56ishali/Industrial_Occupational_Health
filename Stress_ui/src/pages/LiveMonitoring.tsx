import React, { useState } from 'react';
import {
  Grid,
  LayoutGrid,
  Square,
  Play,
  Pause,
  Search,
  Camera as CameraIcon,
  SlidersHorizontal,
  Info
} from 'lucide-react';
import { useMonitoring } from '../context/MonitoringContext';
import { CameraCard } from '../components/monitoring/CameraCard';

export const LiveMonitoring: React.FC = () => {
  const { cameras, isStreamPaused, toggleStreamPause } = useMonitoring();

  const [gridCols, setGridCols] = useState<1 | 2 | 3 | 4>(3);
  const [selectedZone, setSelectedZone] = useState<string>('all');
  const [searchQuery, setSearchQuery] = useState('');

  const filteredCameras = cameras.filter((cam) => {
    if (selectedZone !== 'all' && cam.zone !== selectedZone) return false;
    if (
      searchQuery &&
      !cam.name.toLowerCase().includes(searchQuery.toLowerCase()) &&
      !cam.location.toLowerCase().includes(searchQuery.toLowerCase()) &&
      !cam.id.toLowerCase().includes(searchQuery.toLowerCase())
    ) {
      return false;
    }
    return true;
  });

  const zones = Array.from(new Set(cameras.map((c) => c.zone)));

  const getGridClasses = () => {
    switch (gridCols) {
      case 1:
        return 'grid-cols-1 max-w-4xl mx-auto';
      case 2:
        return 'grid-cols-1 md:grid-cols-2';
      case 4:
        return 'grid-cols-1 sm:grid-cols-2 lg:grid-cols-4';
      case 3:
      default:
        return 'grid-cols-1 sm:grid-cols-2 lg:grid-cols-3';
    }
  };

  return (
    <div className="space-y-6">
      {/* Header & Controls Toolbar */}
      <div className="bg-white p-4 sm:p-5 rounded-2xl border border-slate-200/80 shadow-xs space-y-4">
        <div className="flex flex-col sm:flex-row sm:items-center justify-between gap-4">
          <div>
            <h1 className="text-xl font-bold tracking-tight text-slate-900 flex items-center gap-2">
              Live Monitoring
              <span className="text-xs font-semibold px-2 py-0.5 rounded-full bg-emerald-50 text-emerald-800 border border-emerald-200">
                {cameras.filter((c) => c.status === 'online').length} Streams Online
              </span>
            </h1>
            <p className="text-xs text-slate-500 mt-0.5">
              Multi-person camera streams with real-time indicators.
            </p>
          </div>

          <div className="flex items-center gap-2">
            <button
              onClick={toggleStreamPause}
              className={`px-3.5 py-2 rounded-lg text-xs font-semibold flex items-center gap-1.5 transition-colors ${
                isStreamPaused
                  ? 'bg-emerald-600 hover:bg-emerald-700 text-white'
                  : 'bg-amber-50 hover:bg-amber-100 text-amber-900 border border-amber-200'
              }`}
            >
              {isStreamPaused ? <Play className="w-3.5 h-3.5" /> : <Pause className="w-3.5 h-3.5" />}
              <span>{isStreamPaused ? 'Resume Streams' : 'Pause Telemetry'}</span>
            </button>
          </div>
        </div>

        {/* Filter and Grid Controls */}
        <div className="flex flex-wrap items-center justify-between gap-3 pt-3 border-t border-slate-100 text-xs">
          {/* Left: Search & Filter */}
          <div className="flex flex-wrap items-center gap-2.5">
            <div className="relative w-52 sm:w-64">
              <Search className="w-3.5 h-3.5 text-slate-400 absolute left-2.5 top-1/2 -translate-y-1/2" />
              <input
                type="text"
                placeholder="Search camera or location..."
                value={searchQuery}
                onChange={(e) => setSearchQuery(e.target.value)}
                className="w-full pl-8 pr-3 py-1.5 text-xs bg-slate-50 border border-slate-200 rounded-lg focus:outline-hidden focus:bg-white focus:border-teal-500"
              />
            </div>

            <select
              value={selectedZone}
              onChange={(e) => setSelectedZone(e.target.value)}
              className="px-2.5 py-1.5 bg-slate-50 border border-slate-200 rounded-lg text-slate-700 focus:outline-hidden focus:bg-white focus:border-teal-500 cursor-pointer"
            >
              <option value="all">All Office Zones</option>
              {zones.map((z) => (
                <option key={z} value={z}>
                  {z}
                </option>
              ))}
            </select>
          </div>

          {/* Right: Layout Switcher */}
          <div className="flex items-center gap-1 bg-slate-100 p-1 rounded-lg border border-slate-200/80">
            <button
              onClick={() => setGridCols(1)}
              className={`p-1.5 rounded-md transition-colors ${
                gridCols === 1 ? 'bg-white shadow-xs text-teal-700 font-bold' : 'text-slate-500 hover:text-slate-900'
              }`}
              title="Single Focused View (1x1)"
            >
              <Square className="w-3.5 h-3.5" />
            </button>
            <button
              onClick={() => setGridCols(2)}
              className={`p-1.5 rounded-md transition-colors ${
                gridCols === 2 ? 'bg-white shadow-xs text-teal-700 font-bold' : 'text-slate-500 hover:text-slate-900'
              }`}
              title="Dual Grid View (2 Columns)"
            >
              <Grid className="w-3.5 h-3.5" />
            </button>
            <button
              onClick={() => setGridCols(3)}
              className={`p-1.5 rounded-md transition-colors ${
                gridCols === 3 ? 'bg-white shadow-xs text-teal-700 font-bold' : 'text-slate-500 hover:text-slate-900'
              }`}
              title="Standard Enterprise Wall (3 Columns)"
            >
              <LayoutGrid className="w-3.5 h-3.5" />
            </button>
            <button
              onClick={() => setGridCols(4)}
              className={`p-1.5 rounded-md transition-colors ${
                gridCols === 4 ? 'bg-white shadow-xs text-teal-700 font-bold' : 'text-slate-500 hover:text-slate-900'
              }`}
              title="High-Density Matrix (4 Columns)"
            >
              <SlidersHorizontal className="w-3.5 h-3.5" />
            </button>
          </div>
        </div>
      </div>

      {/* Multi-Person Camera Grid Matrix */}
      {filteredCameras.length > 0 ? (
        <div className={`grid gap-4 sm:gap-6 ${getGridClasses()}`}>
          {filteredCameras.map((cam) => (
            <CameraCard key={cam.id} camera={cam} isDetailed={gridCols <= 2} />
          ))}
        </div>
      ) : (
        <div className="bg-white rounded-2xl border border-slate-200 p-12 text-center text-slate-500 space-y-3">
          <CameraIcon className="w-12 h-12 text-slate-300 mx-auto" />
          <h3 className="text-base font-bold text-slate-800">No matching camera feeds found</h3>
          <p className="text-xs text-slate-500 max-w-sm mx-auto">
            Try adjusting your search query or reset your zone filter.
          </p>
        </div>
      )}
    </div>
  );
};
