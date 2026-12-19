import {
  CameraStream,
  DetectedPerson,
  AlertItem,
  ReportItem,
  OfficeZone,
  StressThresholdConfig,
  SHAPContribution
} from '../types';
import {
  INITIAL_CAMERAS,
  INITIAL_ALERTS,
  INITIAL_REPORTS,
  INITIAL_ZONES,
  INITIAL_THRESHOLDS,
  getPersonSHAPContributions,
  generatePersonHistoryPoints,
  generateAnalyticsSeries
} from './mockApi';

export const USE_MOCK_API = true;
export const API_BASE_URL = 'http://localhost:8000/api';

export const api = {
  // Cameras & Multi-person streams
  async getCameras(): Promise<CameraStream[]> {
    if (USE_MOCK_API) {
      return [...INITIAL_CAMERAS];
    }
    const res = await fetch(`${API_BASE_URL}/cameras`);
    return res.json();
  },

  async addCamera(camera: Partial<CameraStream>): Promise<CameraStream> {
    if (USE_MOCK_API) {
      const newCam: CameraStream = {
        id: `CAM-0${INITIAL_CAMERAS.length + 1}`,
        name: camera.name || 'New Office Camera',
        location: camera.location || 'Building A, Floor 1',
        zone: camera.zone || 'Open Workspace',
        type: camera.type || 'IP Camera',
        ipAddress: camera.ipAddress || '192.168.1.120:554',
        status: 'online',
        fps: 30,
        latencyMs: 35,
        resolution: camera.resolution || '1920x1080 @ 30fps',
        peopleCount: 0,
        people: [],
        lastActive: 'Just now',
        coordinates: { x: 300, y: 200 }
      };
      INITIAL_CAMERAS.push(newCam);
      return newCam;
    }
    const res = await fetch(`${API_BASE_URL}/cameras`, {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify(camera),
    });
    return res.json();
  },

  async testCameraConnection(cameraId: string): Promise<{ success: boolean; latencyMs: number; message: string }> {
    if (USE_MOCK_API) {
      await new Promise((r) => setTimeout(r, 400));
      return {
        success: true,
        latencyMs: Math.floor(25 + Math.random() * 15),
        message: 'RTSP video stream handshake acknowledged.'
      };
    }
    const res = await fetch(`${API_BASE_URL}/cameras/${cameraId}/test`);
    return res.json();
  },

  // Persons / Subjects (Extracted from all cameras)
  async getAllPeople(): Promise<DetectedPerson[]> {
    if (USE_MOCK_API) {
      return INITIAL_CAMERAS.flatMap((c) => c.people);
    }
    const res = await fetch(`${API_BASE_URL}/people`);
    return res.json();
  },

  async getPersonHistory(baseScore = 35) {
    if (USE_MOCK_API) {
      return generatePersonHistoryPoints(baseScore);
    }
    const res = await fetch(`${API_BASE_URL}/people/history`);
    return res.json();
  },

  async getPersonSHAP(person: DetectedPerson): Promise<SHAPContribution[]> {
    if (USE_MOCK_API) {
      return getPersonSHAPContributions(person);
    }
    const res = await fetch(`${API_BASE_URL}/explainability/${person.anonymousId}`);
    return res.json();
  },

  // Alerts
  async getAlerts(): Promise<AlertItem[]> {
    if (USE_MOCK_API) {
      return [...INITIAL_ALERTS];
    }
    const res = await fetch(`${API_BASE_URL}/alerts`);
    return res.json();
  },

  async acknowledgeAlert(alertId: string): Promise<void> {
    if (USE_MOCK_API) {
      const alt = INITIAL_ALERTS.find((a) => a.id === alertId);
      if (alt) alt.status = 'acknowledged';
      return;
    }
    await fetch(`${API_BASE_URL}/alerts/${alertId}/acknowledge`, { method: 'POST' });
  },

  async resolveAlert(alertId: string): Promise<void> {
    if (USE_MOCK_API) {
      const alt = INITIAL_ALERTS.find((a) => a.id === alertId);
      if (alt) alt.status = 'resolved';
      return;
    }
    await fetch(`${API_BASE_URL}/alerts/${alertId}/resolve`, { method: 'POST' });
  },

  // Reports
  async getReports(): Promise<ReportItem[]> {
    if (USE_MOCK_API) {
      return [...INITIAL_REPORTS];
    }
    const res = await fetch(`${API_BASE_URL}/reports`);
    return res.json();
  },

  async generateReport(payload: {
    anonymousId?: string;
    department?: string;
    dateRange: string;
    includeShap: boolean;
  }): Promise<ReportItem> {
    if (USE_MOCK_API) {
      const newReport: ReportItem = {
        id: `REP-${Math.floor(100 + Math.random() * 900)}`,
        reportCode: `RPT-${(payload.anonymousId || payload.department || 'ALL').toUpperCase()}-${new Date()
          .toISOString()
          .slice(0, 10)
          .replace(/-/g, '')}`,
        anonymousId: payload.anonymousId || payload.department || 'Workplace Aggregate',
        department: payload.department || 'Engineering',
        sessionDate: new Date().toISOString().slice(0, 10),
        durationMinutes: 360,
        averageStressScore: 38.4,
        stressCategory: 'acute',
        avgHeartRate: 78,
        avgHRV: 54,
        cameraUsed: 'CAM-01, CAM-02',
        status: 'Completed',
        generatedAt: new Date().toLocaleString(),
        generatedBy: 'System Auto-Trigger',
        hasShapSummary: payload.includeShap,
        notes: 'Generated via Workplace Wellness Platform.'
      };
      INITIAL_REPORTS.unshift(newReport);
      return newReport;
    }
    const res = await fetch(`${API_BASE_URL}/reports/generate`, {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify(payload),
    });
    return res.json();
  },

  // Office Zones
  async getOfficeZones(): Promise<OfficeZone[]> {
    if (USE_MOCK_API) {
      return [...INITIAL_ZONES];
    }
    const res = await fetch(`${API_BASE_URL}/zones`);
    return res.json();
  },

  // Analytics
  async getAnalytics(period: 'today' | '7d' | '30d') {
    if (USE_MOCK_API) {
      return generateAnalyticsSeries(period);
    }
    const res = await fetch(`${API_BASE_URL}/analytics?period=${period}`);
    return res.json();
  },

  // Thresholds
  async getThresholds(): Promise<StressThresholdConfig> {
    if (USE_MOCK_API) {
      return { ...INITIAL_THRESHOLDS };
    }
    const res = await fetch(`${API_BASE_URL}/settings/thresholds`);
    return res.json();
  },

  async updateThresholds(config: StressThresholdConfig): Promise<StressThresholdConfig> {
    if (USE_MOCK_API) {
      Object.assign(INITIAL_THRESHOLDS, config);
      return { ...INITIAL_THRESHOLDS };
    }
    const res = await fetch(`${API_BASE_URL}/settings/thresholds`, {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify(config),
    });
    return res.json();
  }
};
