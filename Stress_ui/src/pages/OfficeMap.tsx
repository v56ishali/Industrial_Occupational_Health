import React, { useState, useEffect } from 'react';
import { useNavigate } from 'react-router-dom';
import {
  MapPin,
  Camera,
  Users,
  Eye,
  Video,
  CheckCircle2,
  ExternalLink
} from 'lucide-react';
import { useMonitoring } from '../context/MonitoringContext';
import { FloorPlanMap } from '../components/office/FloorPlanMap';
import { api } from '../services/api';
import { OfficeZone, CameraStream } from '../types';

export const OfficeMap: React.FC = () => {
  const { cameras } = useMonitoring();
  const navigate = useNavigate();

  const [zones, setZones] = useState<OfficeZone[]>([]);
  const [selectedFloor, setSelectedFloor] = useState<number>(2);
  const [showCoverage, setShowCoverage] = useState(true);
  const [selectedCamera, setSelectedCamera] = useState<CameraStream | null>(null);

  useEffect(() => {
    api.getOfficeZones().then(setZones);
  }, []);

  const floorZones = zones.filter((z) => z.floor === selectedFloor);
  const onlineCams = cameras.filter((c) => c.status === 'online');

  return (
    <div className="space-y-6">
      {/* Top Banner */}
      <div className="bg-white p-5 rounded-2xl border border-slate-200/80 shadow-xs flex flex-col md:flex-row md:items-center justify-between gap-4">
        <div>
          <h1 className="text-xl font-bold tracking-tight text-slate-900 flex items-center gap-2">
            Office Map
            <span className="text-xs font-semibold px-2 py-0.5 rounded-full bg-teal-50 text-teal-800 border border-teal-200">
              Floor {selectedFloor}
            </span>
          </h1>
          <p className="text-xs text-slate-500 mt-0.5">
            Floor plan and camera coverage.
          </p>
        </div>

        {/* Floor Switcher & Coverage */}
        <div className="flex flex-wrap items-center gap-2 text-xs">
          <div className="flex items-center gap-1 bg-slate-100 p-1 rounded-lg border border-slate-200">
            <button
              onClick={() => setSelectedFloor(1)}
              className={`px-3 py-1 rounded-md font-semibold transition-colors ${
                selectedFloor === 1
                  ? 'bg-white text-teal-700 shadow-xs'
                  : 'text-slate-600 hover:text-slate-900'
              }`}
            >
              Floor 1 (Reception & Break Area)
            </button>
            <button
              onClick={() => setSelectedFloor(2)}
              className={`px-3 py-1 rounded-md font-semibold transition-colors ${
                selectedFloor === 2
                  ? 'bg-white text-teal-700 shadow-xs'
                  : 'text-slate-600 hover:text-slate-900'
              }`}
            >
              Floor 2 (Workspace & Dev)
            </button>
          </div>

          <button
            onClick={() => setShowCoverage(!showCoverage)}
            className={`px-3 py-1.5 rounded-lg border font-semibold flex items-center gap-1.5 transition-colors ${
              showCoverage
                ? 'bg-teal-50 text-teal-700 border-teal-200'
                : 'bg-slate-50 text-slate-600 border-slate-200'
            }`}
          >
            <Eye className="w-3.5 h-3.5" />
            <span>{showCoverage ? 'Coverage Cones ON' : 'Coverage Cones OFF'}</span>
          </button>
        </div>
      </div>

      {/* Main Map & Camera Inspector */}
      <div className="grid grid-cols-1 lg:grid-cols-3 gap-6">
        <div className="lg:col-span-2">
          <FloorPlanMap
            cameras={cameras}
            zones={floorZones}
            selectedCameraId={selectedCamera?.id || null}
            onSelectCamera={(cam) => setSelectedCamera(cam)}
            showCoverage={showCoverage}
          />
        </div>

        {/* Selected Camera Drawer */}
        <div className="space-y-4">
          <div className="bg-white p-5 rounded-2xl border border-slate-200/80 shadow-xs space-y-4">
            <h3 className="text-sm font-bold text-slate-900 flex items-center gap-2">
              <Camera className="w-4 h-4 text-teal-600" />
              <span>Camera Details</span>
            </h3>

            {selectedCamera ? (
              <div className="space-y-3 text-xs">
                <div className="p-3 bg-slate-50 rounded-xl border border-slate-200/70 space-y-1">
                  <div className="font-bold text-slate-900">{selectedCamera.name}</div>
                  <div className="text-slate-500">{selectedCamera.location}</div>
                  <div className="text-[11px] font-mono text-slate-400 mt-0.5">
                    IP: {selectedCamera.ipAddress}
                  </div>
                </div>

                <div className="grid grid-cols-2 gap-2 text-center">
                  <div className="p-2 bg-slate-50 rounded-lg">
                    <span className="text-[10px] text-slate-400 block">Status</span>
                    <span
                      className={`font-bold uppercase ${
                        selectedCamera.status === 'online' ? 'text-emerald-600' : 'text-slate-400'
                      }`}
                    >
                      {selectedCamera.status}
                    </span>
                  </div>

                  <div className="p-2 bg-slate-50 rounded-lg">
                    <span className="text-[10px] text-slate-400 block">People Detected</span>
                    <span className="font-bold text-teal-700 font-mono">
                      {selectedCamera.people.length}
                    </span>
                  </div>

                  <div className="p-2 bg-slate-50 rounded-lg">
                    <span className="text-[10px] text-slate-400 block">Frame Rate</span>
                    <span className="font-bold text-slate-800 font-mono">{selectedCamera.fps} FPS</span>
                  </div>

                  <div className="p-2 bg-slate-50 rounded-lg">
                    <span className="text-[10px] text-slate-400 block">Latency</span>
                    <span className="font-bold text-slate-800 font-mono">{selectedCamera.latencyMs} ms</span>
                  </div>
                </div>

                <button
                  onClick={() => navigate('/monitoring')}
                  className="w-full py-2 bg-teal-600 hover:bg-teal-700 text-white font-semibold rounded-lg flex items-center justify-center gap-1.5 transition-colors shadow-xs"
                >
                  <span>Open Live View</span>
                  <ExternalLink className="w-3.5 h-3.5" />
                </button>
              </div>
            ) : (
              <div className="p-8 text-center text-slate-400 text-xs space-y-2">
                <MapPin className="w-8 h-8 text-slate-300 mx-auto" />
                <p>Click on any camera icon on the floor plan to inspect its location, status, and detected people.</p>
              </div>
            )}
          </div>

          {/* Zones Summary */}
          <div className="bg-white p-5 rounded-2xl border border-slate-200/80 shadow-xs space-y-3">
            <h3 className="text-sm font-bold text-slate-900">Floor Zones Overview</h3>
            <div className="space-y-2 text-xs">
              {floorZones.map((zone) => (
                <div
                  key={zone.id}
                  className="p-2.5 bg-slate-50 rounded-lg border border-slate-200/60 flex items-center justify-between"
                >
                  <div>
                    <div className="font-semibold text-slate-900">{zone.name}</div>
                    <div className="text-[10px] text-slate-500">
                      {zone.peopleCount} people • {zone.activeCameras} camera active
                    </div>
                  </div>
                  <span
                    className={`text-[10px] font-bold px-2 py-0.5 rounded-full ${
                      zone.dominantStressLevel === 'normal'
                        ? 'bg-emerald-50 text-emerald-700 border border-emerald-200'
                        : 'bg-amber-50 text-amber-800 border border-amber-200'
                    }`}
                  >
                    Score: {zone.aggregateStressScore}
                  </span>
                </div>
              ))}
            </div>
          </div>
        </div>
      </div>
    </div>
  );
};
