import { CameraStream, DetectedPerson, AlertItem, StressLevel } from '../types';
import { INITIAL_CAMERAS } from './mockApi';

export type CameraUpdateCallback = (cameras: CameraStream[]) => void;
export type AlertCallback = (alert: AlertItem) => void;

class MonitoringWebSocketService {
  private socket: WebSocket | null = null;
  private isConnected = false;
  private isMockMode = true;
  private mockTimer: number | null = null;
  private cameraListeners: Set<CameraUpdateCallback> = new Set();
  private alertListeners: Set<AlertCallback> = new Set();

  private camerasState: CameraStream[] = JSON.parse(JSON.stringify(INITIAL_CAMERAS));

  constructor() {
    this.startMockSimulation();
  }

  public connect(wsUrl = 'ws://localhost:8000/ws/monitoring') {
    try {
      this.socket = new WebSocket(wsUrl);

      this.socket.onopen = () => {
        this.isConnected = true;
        this.isMockMode = false;
        this.stopMockSimulation();
        console.log('[AuraPulse WS] Connected to live Python AI WebSocket backend');
      };

      this.socket.onmessage = (event) => {
        try {
          const data = JSON.parse(event.data);
          if (data.type === 'CAMERA_STREAMS_UPDATE') {
            this.broadcastCameras(data.payload);
          } else if (data.type === 'ALERT_TRIGGERED') {
            this.broadcastAlert(data.payload);
          }
        } catch (e) {
          console.error('[AuraPulse WS] Error parsing message', e);
        }
      };

      this.socket.onerror = () => {
        this.fallbackToMock();
      };

      this.socket.onclose = () => {
        this.isConnected = false;
        this.fallbackToMock();
      };
    } catch {
      this.fallbackToMock();
    }
  }

  public disconnect() {
    if (this.socket) {
      this.socket.close();
      this.socket = null;
    }
    this.stopMockSimulation();
    this.isConnected = false;
  }

  public onCamerasUpdate(callback: CameraUpdateCallback): () => void {
    this.cameraListeners.add(callback);
    return () => this.cameraListeners.delete(callback);
  }

  public onAlert(callback: AlertCallback): () => void {
    this.alertListeners.add(callback);
    return () => this.alertListeners.delete(callback);
  }

  public getStatus() {
    return {
      connected: this.isConnected,
      isMockMode: this.isMockMode
    };
  }

  private broadcastCameras(cameras: CameraStream[]) {
    this.cameraListeners.forEach((cb) => cb(cameras));
  }

  private broadcastAlert(alert: AlertItem) {
    this.alertListeners.forEach((cb) => cb(alert));
  }

  private fallbackToMock() {
    this.isMockMode = true;
    this.isConnected = false;
    this.startMockSimulation();
  }

  private startMockSimulation() {
    if (this.mockTimer !== null) return;

    // Simulate multi-person micro-jitter updates every 1.5s
    this.mockTimer = window.setInterval(() => {
      this.camerasState = this.camerasState.map((camera) => {
        if (camera.status !== 'online') return camera;

        const updatedPeople = camera.people.map((person) => {
          // Subtle realistic jitter
          const delta = (Math.random() - 0.49) * 1.8;
          const newScore = Math.min(95, Math.max(12, Number((person.stressScore + delta).toFixed(1))));
          const newHR = Math.round(person.heartRate + (Math.random() - 0.5) * 2);
          const newHRV = Math.round(Math.max(18, person.hrv - delta * 0.4));
          const newEar = Number(Math.max(0.18, Math.min(0.35, person.ear + (Math.random() - 0.5) * 0.01)).toFixed(2));
          const newMar = Number(Math.max(0.08, Math.min(0.42, person.mar + (Math.random() - 0.5) * 0.02)).toFixed(2));

          let level: StressLevel = 'normal';
          if (newScore >= 66) level = 'chronic';
          else if (newScore >= 33) level = 'acute';

          return {
            ...person,
            stressScore: newScore,
            stressLevel: level,
            heartRate: newHR,
            hrv: newHRV,
            ear: newEar,
            mar: newMar,
            lastSeen: 'Just now'
          };
        });

        return {
          ...camera,
          people: updatedPeople,
          fps: Number((29.5 + Math.random() * 0.8).toFixed(1)),
          latencyMs: Math.round(camera.latencyMs + (Math.random() - 0.5) * 2)
        };
      });

      this.broadcastCameras(this.camerasState);
    }, 1400);
  }

  private stopMockSimulation() {
    if (this.mockTimer !== null) {
      clearInterval(this.mockTimer);
      this.mockTimer = null;
    }
  }
}

export const wsService = new MonitoringWebSocketService();
