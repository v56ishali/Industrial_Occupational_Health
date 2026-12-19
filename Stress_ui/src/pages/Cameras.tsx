import React, { useState } from 'react';
import {
  Camera as CameraIcon,
  Plus,
  RefreshCw,
  Video,
  CheckCircle2,
  Search,
  ExternalLink
} from 'lucide-react';
import { useMonitoring } from '../context/MonitoringContext';
import { Modal } from '../components/common/Modal';
import { api } from '../services/api';
import { CameraStream } from '../types';
import { useNavigate } from 'react-router-dom';

export const Cameras: React.FC = () => {
  const { cameras, refreshData } = useMonitoring();
  const navigate = useNavigate();

  const [addModalOpen, setAddModalOpen] = useState(false);
  const [testingId, setTestingId] = useState<string | null>(null);
  const [testResult, setTestResult] = useState<{ id: string; latency: number; msg: string } | null>(null);
  const [searchQuery, setSearchQuery] = useState('');

  const [formData, setFormData] = useState({
    name: '',
    location: '',
    zone: 'Open Workspace',
    type: 'IP Camera' as CameraStream['type'],
    ipAddress: '',
    resolution: '1920x1080 @ 30fps',
  });

  const handleTestConnection = async (camId: string) => {
    setTestingId(camId);
    setTestResult(null);
    const res = await api.testCameraConnection(camId);
    setTestingId(null);
    setTestResult({ id: camId, latency: res.latencyMs, msg: res.message });
  };

  const handleAddCamera = async (e: React.FormEvent) => {
    e.preventDefault();
    await api.addCamera(formData);
    await refreshData();
    setAddModalOpen(false);
    setFormData({
      name: '',
      location: '',
      zone: 'Open Workspace',
      type: 'IP Camera',
      ipAddress: '',
      resolution: '1920x1080 @ 30fps',
    });
  };

  const filteredCameras = cameras.filter(
    (c) =>
      c.name.toLowerCase().includes(searchQuery.toLowerCase()) ||
      c.location.toLowerCase().includes(searchQuery.toLowerCase()) ||
      c.ipAddress.toLowerCase().includes(searchQuery.toLowerCase()) ||
      c.id.toLowerCase().includes(searchQuery.toLowerCase())
  );

  return (
    <div className="space-y-6">
      {/* Top Banner */}
      <div className="bg-white p-5 rounded-2xl border border-slate-200/80 shadow-xs flex flex-col sm:flex-row sm:items-center justify-between gap-4">
        <div>
          <h1 className="text-xl font-bold tracking-tight text-slate-900 flex items-center gap-2">
            Cameras
            <span className="text-xs font-semibold px-2 py-0.5 rounded-full bg-teal-50 text-teal-800 border border-teal-200">
              {cameras.length} Connected
            </span>
          </h1>
          <p className="text-xs text-slate-500 mt-0.5">
            Connected camera endpoints and stream management.
          </p>
        </div>

        <button
          onClick={() => setAddModalOpen(true)}
          className="px-3.5 py-2 bg-teal-600 hover:bg-teal-700 text-white text-xs font-semibold rounded-lg shadow-xs flex items-center gap-1.5 transition-colors"
        >
          <Plus className="w-3.5 h-3.5" />
          <span>Add Camera</span>
        </button>
      </div>

      {/* Filter Ribbon */}
      <div className="bg-white p-4 rounded-xl border border-slate-200/80 shadow-xs flex flex-wrap items-center justify-between gap-3 text-xs">
        <div className="relative w-64 sm:w-80">
          <Search className="w-3.5 h-3.5 text-slate-400 absolute left-3 top-1/2 -translate-y-1/2" />
          <input
            type="text"
            placeholder="Search by camera name, location, or IP..."
            value={searchQuery}
            onChange={(e) => setSearchQuery(e.target.value)}
            className="w-full pl-8 pr-3 py-1.5 text-xs bg-slate-50 border border-slate-200 rounded-lg focus:outline-hidden focus:bg-white focus:border-teal-500"
          />
        </div>

        <div className="flex items-center gap-4 text-slate-500 text-[11px]">
          <span className="flex items-center gap-1.5">
            <span className="w-2 h-2 rounded-full bg-emerald-500" />
            <span>{cameras.filter((c) => c.status === 'online').length} Online</span>
          </span>
          <span className="flex items-center gap-1.5">
            <span className="w-2 h-2 rounded-full bg-slate-400" />
            <span>{cameras.filter((c) => c.status === 'offline').length} Offline</span>
          </span>
        </div>
      </div>

      {/* Cameras Table */}
      <div className="bg-white rounded-2xl border border-slate-200/80 shadow-xs overflow-hidden">
        <div className="overflow-x-auto">
          <table className="w-full text-left text-xs">
            <thead className="bg-slate-50 text-slate-600 font-semibold border-b border-slate-200 uppercase tracking-wider text-[10px]">
              <tr>
                <th className="py-3 px-4">Camera ID & Name</th>
                <th className="py-3 px-4">Location / Zone</th>
                <th className="py-3 px-4">Stream Type</th>
                <th className="py-3 px-4">IP Address / URL</th>
                <th className="py-3 px-4">Status & FPS</th>
                <th className="py-3 px-4">People Detected</th>
                <th className="py-3 px-4 text-right">Actions</th>
              </tr>
            </thead>
            <tbody className="divide-y divide-slate-100 font-medium">
              {filteredCameras.map((cam) => (
                <tr key={cam.id} className="hover:bg-slate-50/80 transition-colors">
                  <td className="py-3 px-4">
                    <div className="flex items-center gap-2.5">
                      <div className="w-8 h-8 rounded-lg bg-teal-50 border border-teal-200/60 text-teal-800 flex items-center justify-center shrink-0">
                        <CameraIcon className="w-4 h-4" />
                      </div>
                      <div>
                        <div className="font-bold text-slate-900">{cam.name}</div>
                        <div className="text-[10px] font-mono text-slate-400">{cam.id}</div>
                      </div>
                    </div>
                  </td>

                  <td className="py-3 px-4">
                    <div className="text-slate-800">{cam.location}</div>
                    <div className="text-[10px] text-slate-400">{cam.zone}</div>
                  </td>

                  <td className="py-3 px-4">
                    <span className="px-2 py-0.5 rounded-md bg-slate-100 text-slate-700 font-medium text-[11px] border border-slate-200">
                      {cam.type}
                    </span>
                  </td>

                  <td className="py-3 px-4 font-mono text-slate-600 text-[11px]">
                    {cam.ipAddress}
                  </td>

                  <td className="py-3 px-4">
                    <div className="flex items-center gap-1.5">
                      <span
                        className={`w-2 h-2 rounded-full ${
                          cam.status === 'online' ? 'bg-emerald-500 animate-pulse' : 'bg-slate-400'
                        }`}
                      />
                      <span
                        className={`font-bold capitalize ${
                          cam.status === 'online' ? 'text-emerald-700' : 'text-slate-500'
                        }`}
                      >
                        {cam.status}
                      </span>
                    </div>
                    <div className="text-[10px] text-slate-400 font-mono mt-0.5">
                      {cam.fps ? `${cam.fps} FPS` : '0 FPS'}
                    </div>
                  </td>

                  <td className="py-3 px-4">
                    <span className="font-mono font-bold text-teal-700">{cam.people.length} people</span>
                  </td>

                  <td className="py-3 px-4 text-right space-x-2">
                    <button
                      onClick={() => handleTestConnection(cam.id)}
                      disabled={testingId === cam.id}
                      className="px-2.5 py-1 text-xs font-semibold text-slate-700 hover:text-slate-900 bg-slate-100 hover:bg-slate-200 rounded-lg inline-flex items-center gap-1 transition-colors disabled:opacity-50"
                    >
                      <RefreshCw className={`w-3 h-3 ${testingId === cam.id ? 'animate-spin' : ''}`} />
                      <span>{testingId === cam.id ? 'Testing...' : 'Test'}</span>
                    </button>

                    <button
                      onClick={() => navigate('/monitoring')}
                      className="px-2.5 py-1 text-xs font-semibold text-teal-600 hover:text-teal-700 hover:bg-teal-50 rounded-lg inline-flex items-center gap-1 transition-colors"
                    >
                      <span>View Feed</span>
                      <ExternalLink className="w-3 h-3" />
                    </button>
                  </td>
                </tr>
              ))}
            </tbody>
          </table>
        </div>
      </div>

      {/* Ping Test Notification Banner */}
      {testResult && (
        <div className="p-4 bg-emerald-50 border border-emerald-200 rounded-xl text-xs text-emerald-800 flex items-center justify-between">
          <div className="flex items-center gap-2">
            <CheckCircle2 className="w-4 h-4 text-emerald-600 shrink-0" />
            <span>
              Endpoint acknowledged in <strong>{testResult.latency} ms</strong>. {testResult.msg}
            </span>
          </div>
          <button
            onClick={() => setTestResult(null)}
            className="text-emerald-700 hover:text-emerald-900 font-bold"
          >
            Dismiss
          </button>
        </div>
      )}

      {/* Add Camera Modal */}
      <Modal
        isOpen={addModalOpen}
        onClose={() => setAddModalOpen(false)}
        title="Add Camera Stream"
        subtitle="Configure IP Camera, CCTV, Mobile IP Camera, or RTSP Video Source"
      >
        <form onSubmit={handleAddCamera} className="space-y-4 text-xs">
          <div>
            <label className="font-semibold text-slate-700 block mb-1">Camera Display Name</label>
            <input
              type="text"
              required
              placeholder="e.g. Camera 08 — Testing Pod"
              value={formData.name}
              onChange={(e) => setFormData({ ...formData, name: e.target.value })}
              className="w-full px-3 py-2 bg-slate-50 border border-slate-300 rounded-lg focus:outline-hidden focus:border-teal-500 text-slate-900"
            />
          </div>

          <div className="grid grid-cols-2 gap-3">
            <div>
              <label className="font-semibold text-slate-700 block mb-1">Physical Location</label>
              <input
                type="text"
                required
                placeholder="Building A, Floor 2"
                value={formData.location}
                onChange={(e) => setFormData({ ...formData, location: e.target.value })}
                className="w-full px-3 py-2 bg-slate-50 border border-slate-300 rounded-lg focus:outline-hidden focus:border-teal-500 text-slate-900"
              />
            </div>

            <div>
              <label className="font-semibold text-slate-700 block mb-1">Office Zone</label>
              <select
                value={formData.zone}
                onChange={(e) => setFormData({ ...formData, zone: e.target.value })}
                className="w-full px-3 py-2 bg-slate-50 border border-slate-300 rounded-lg focus:outline-hidden focus:border-teal-500 text-slate-900"
              >
                <option value="Open Workspace">Open Workspace</option>
                <option value="Development Area">Development Area</option>
                <option value="Meeting Room">Meeting Room</option>
                <option value="Reception">Reception</option>
                <option value="Conference Room">Conference Room</option>
                <option value="Break Area">Break Area</option>
              </select>
            </div>
          </div>

          <div className="grid grid-cols-2 gap-3">
            <div>
              <label className="font-semibold text-slate-700 block mb-1">Camera Type</label>
              <select
                value={formData.type}
                onChange={(e) => setFormData({ ...formData, type: e.target.value as any })}
                className="w-full px-3 py-2 bg-slate-50 border border-slate-300 rounded-lg focus:outline-hidden focus:border-teal-500 text-slate-900"
              >
                <option value="IP Camera">IP Camera</option>
                <option value="CCTV">CCTV</option>
                <option value="Mobile Phone Camera">Mobile Phone IP Camera</option>
                <option value="Laptop Webcam">Laptop USB Webcam</option>
                <option value="RTSP Camera">RTSP Stream</option>
              </select>
            </div>

            <div>
              <label className="font-semibold text-slate-700 block mb-1">Resolution & Frame Rate</label>
              <input
                type="text"
                value={formData.resolution}
                onChange={(e) => setFormData({ ...formData, resolution: e.target.value })}
                className="w-full px-3 py-2 bg-slate-50 border border-slate-300 rounded-lg focus:outline-hidden focus:border-teal-500 text-slate-900 font-mono"
              />
            </div>
          </div>

          <div>
            <label className="font-semibold text-slate-700 block mb-1">Stream Address / URL</label>
            <input
              type="text"
              required
              placeholder="rtsp://192.168.1.150:554/stream1"
              value={formData.ipAddress}
              onChange={(e) => setFormData({ ...formData, ipAddress: e.target.value })}
              className="w-full px-3 py-2 bg-slate-50 border border-slate-300 rounded-lg focus:outline-hidden focus:border-teal-500 text-slate-900 font-mono"
            />
          </div>

          <div className="pt-4 border-t border-slate-200 flex items-center justify-end gap-2">
            <button
              type="button"
              onClick={() => setAddModalOpen(false)}
              className="px-4 py-2 bg-slate-100 hover:bg-slate-200 text-slate-700 font-medium rounded-lg transition-colors"
            >
              Cancel
            </button>
            <button
              type="submit"
              className="px-4 py-2 bg-teal-600 hover:bg-teal-700 text-white font-semibold rounded-lg shadow-xs transition-colors"
            >
              Save Camera
            </button>
          </div>
        </form>
      </Modal>
    </div>
  );
};
