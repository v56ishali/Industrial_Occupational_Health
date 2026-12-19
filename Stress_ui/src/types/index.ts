// Clean Enterprise Types for Non-Contact Stress Monitoring System

export type StressLevel = 'normal' | 'acute' | 'chronic';

export interface HeadPose {
  pitch: number;
  yaw: number;
  roll: number;
}

export interface DetectedPerson {
  personId: string;
  anonymousId: string;
  cameraId: string;
  cameraName: string;
  zone: string;
  department: string;
  boundingBox: {
    x: number; // percentage (0-100)
    y: number; // percentage (0-100)
    width: number;
    height: number;
  };
  stressScore: number;
  stressLevel: StressLevel;
  heartRate: number; // BPM via POS-rPPG
  hrv: number;       // ms SDNN
  emotion: string;
  ear: number;       // Eye Aspect Ratio
  mar: number;       // Mouth Aspect Ratio
  blinkRate: number; // blinks/min
  yawnCount: number; // yawns/session
  headPose: HeadPose;
  facialTension: number;
  signalQuality: number;
  lastSeen: string;
  trend: 'stable' | 'increasing' | 'decreasing';
}

export interface CameraStream {
  id: string;
  name: string;
  location: string;
  zone: string;
  type: 'IP Camera' | 'CCTV' | 'Mobile Phone Camera' | 'Laptop Webcam' | 'RTSP Camera';
  ipAddress: string;
  status: 'online' | 'offline' | 'degraded';
  fps: number;
  latencyMs: number;
  resolution: string;
  peopleCount: number;
  people: DetectedPerson[];
  lastActive: string;
  coordinates?: { x: number; y: number };
}

export interface SHAPContribution {
  displayName: string;
  value: number;
  unit: string;
  impactScore: number; // percentage 0-100
  impactDirection: 'increases' | 'decreases' | 'neutral';
  description: string;
}

export interface AlertItem {
  id: string;
  timestamp: string;
  personId?: string;
  anonymousId?: string;
  cameraId: string;
  cameraName: string;
  zone: string;
  type:
    | 'Persistent stress-related indicator'
    | 'Acute stress-related indicator'
    | 'Camera offline'
    | 'Poor signal quality'
    | 'Tracking lost'
    | 'High processing load';
  severity: 'low' | 'medium' | 'high';
  status: 'active' | 'acknowledged' | 'resolved';
  description: string;
}

export interface ReportItem {
  id: string;
  reportCode: string;
  anonymousId: string;
  department: string;
  sessionDate: string;
  durationMinutes: number;
  averageStressScore: number;
  stressCategory: StressLevel;
  avgHeartRate: number;
  avgHRV: number;
  cameraUsed: string;
  status: 'Completed' | 'Pending' | 'Archived';
  generatedAt: string;
  generatedBy: string;
  hasShapSummary: boolean;
  notes?: string;
}

export interface OfficeZone {
  id: string;
  name: string;
  floor: number;
  bounds: { x: number; y: number; width: number; height: number };
  activeCameras: number;
  totalCameras: number;
  peopleCount: number;
  aggregateStressScore: number;
  dominantStressLevel: StressLevel;
}

export interface StressThresholdConfig {
  normalMax: number;   // default: 32.9 (< 33)
  acuteMax: number;    // default: 65.9 (33 - 65.9)
  chronicMin: number;  // default: 66.0 (>= 66)
  temporalWindowMinutes: number;
  minSignalQuality: number;
}

// Aliases for seamless Python backend mapping
export type PersonReading = DetectedPerson;
export type Camera = CameraStream;
