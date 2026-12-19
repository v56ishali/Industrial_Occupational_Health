import React, { createContext, useContext, useState, useEffect, useCallback } from 'react';
import { CameraStream, DetectedPerson, AlertItem, StressLevel } from '../types';
import { api } from '../services/api';
import { wsService } from '../services/websocket';
import { useSettings } from './SettingsContext';

interface MonitoringContextType {
  cameras: CameraStream[];
  allPeople: DetectedPerson[];
  alerts: AlertItem[];
  selectedPerson: DetectedPerson | null;
  isDrawerOpen: boolean;
  isStreamPaused: boolean;
  isMockMode: boolean;
  isConnected: boolean;
  selectedCameraId: string | null;
  openPersonDrawer: (person: DetectedPerson) => void;
  closePersonDrawer: () => void;
  toggleStreamPause: () => void;
  setSelectedCameraId: (id: string | null) => void;
  acknowledgeAlert: (alertId: string) => Promise<void>;
  resolveAlert: (alertId: string) => Promise<void>;
  refreshData: () => Promise<void>;
  stats: {
    totalCameras: number;
    onlineCameras: number;
    totalMonitored: number;
    normalCount: number;
    acuteCount: number;
    chronicCount: number;
    activeAlertsCount: number;
    avgStressScore: number;
  };
}

const MonitoringContext = createContext<MonitoringContextType | undefined>(undefined);

export const MonitoringProvider: React.FC<{ children: React.ReactNode }> = ({ children }) => {
  const { thresholds } = useSettings();
  const [cameras, setCameras] = useState<CameraStream[]>([]);
  const [alerts, setAlerts] = useState<AlertItem[]>([]);
  const [selectedPerson, setSelectedPerson] = useState<DetectedPerson | null>(null);
  const [isDrawerOpen, setIsDrawerOpen] = useState(false);
  const [isStreamPaused, setIsStreamPaused] = useState(false);
  const [selectedCameraId, setSelectedCameraId] = useState<string | null>(null);
  const [wsStatus, setWsStatus] = useState(wsService.getStatus());

  const refreshData = useCallback(async () => {
    try {
      const [cams, alrts] = await Promise.all([api.getCameras(), api.getAlerts()]);
      setCameras(cams);
      setAlerts(alrts);
    } catch (e) {
      console.error('Failed to fetch monitoring data', e);
    }
  }, []);

  useEffect(() => {
    refreshData();
  }, [refreshData]);

  // Subscribe to live multi-person camera stream updates
  useEffect(() => {
    const unsubCameras = wsService.onCamerasUpdate((updatedCameras) => {
      if (isStreamPaused) return;

      // Recalculate stress tiers based on dynamic settings thresholds
      const processed = updatedCameras.map((cam) => ({
        ...cam,
        people: cam.people.map((p) => {
          let lvl: StressLevel = 'normal';
          if (p.stressScore >= thresholds.chronicMin) lvl = 'chronic';
          else if (p.stressScore > thresholds.normalMax) lvl = 'acute';
          return { ...p, stressLevel: lvl };
        })
      }));

      setCameras(processed);

      // If drawer is open, keep selected person synced with latest telemetry
      setSelectedPerson((prev) => {
        if (!prev) return null;
        for (const c of processed) {
          const match = c.people.find((p) => p.anonymousId === prev.anonymousId || p.personId === prev.personId);
          if (match) return match;
        }
        return prev;
      });
    });

    const unsubAlert = wsService.onAlert((newAlert) => {
      setAlerts((prev) => [newAlert, ...prev]);
    });

    const timer = setInterval(() => setWsStatus(wsService.getStatus()), 2500);

    return () => {
      unsubCameras();
      unsubAlert();
      clearInterval(timer);
    };
  }, [isStreamPaused, thresholds]);

  const openPersonDrawer = (person: DetectedPerson) => {
    setSelectedPerson(person);
    setIsDrawerOpen(true);
  };

  const closePersonDrawer = () => {
    setIsDrawerOpen(false);
    setSelectedPerson(null);
  };

  const toggleStreamPause = () => {
    setIsStreamPaused((prev) => !prev);
  };

  const acknowledgeAlert = async (alertId: string) => {
    await api.acknowledgeAlert(alertId);
    setAlerts((prev) => prev.map((a) => (a.id === alertId ? { ...a, status: 'acknowledged' } : a)));
  };

  const resolveAlert = async (alertId: string) => {
    await api.resolveAlert(alertId);
    setAlerts((prev) => prev.map((a) => (a.id === alertId ? { ...a, status: 'resolved' } : a)));
  };

  // Flatten all detected people across online cameras
  const allPeople = cameras.filter((c) => c.status === 'online').flatMap((c) => c.people);

  const normalCount = allPeople.filter((p) => p.stressScore <= thresholds.normalMax).length;
  const chronicCount = allPeople.filter((p) => p.stressScore >= thresholds.chronicMin).length;
  const acuteCount = allPeople.filter(
    (p) => p.stressScore > thresholds.normalMax && p.stressScore < thresholds.chronicMin
  ).length;

  const avgStress = allPeople.length
    ? Number((allPeople.reduce((acc, p) => acc + p.stressScore, 0) / allPeople.length).toFixed(1))
    : 0;

  const stats = {
    totalCameras: cameras.length,
    onlineCameras: cameras.filter((c) => c.status === 'online').length,
    totalMonitored: allPeople.length,
    normalCount,
    acuteCount,
    chronicCount,
    activeAlertsCount: alerts.filter((a) => a.status === 'active').length,
    avgStressScore: avgStress
  };

  return (
    <MonitoringContext.Provider
      value={{
        cameras,
        allPeople,
        alerts,
        selectedPerson,
        isDrawerOpen,
        isStreamPaused,
        isMockMode: wsStatus.isMockMode,
        isConnected: wsStatus.connected || wsStatus.isMockMode,
        selectedCameraId,
        openPersonDrawer,
        closePersonDrawer,
        toggleStreamPause,
        setSelectedCameraId,
        acknowledgeAlert,
        resolveAlert,
        refreshData,
        stats
      }}
    >
      {children}
    </MonitoringContext.Provider>
  );
};

export const useMonitoring = () => {
  const context = useContext(MonitoringContext);
  if (!context) {
    throw new Error('useMonitoring must be used within a MonitoringProvider');
  }
  return context;
};
