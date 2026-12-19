import React, { createContext, useContext, useState } from 'react';
import { StressThresholdConfig } from '../types';
import { INITIAL_THRESHOLDS } from '../services/mockApi';

interface SettingsContextType {
  thresholds: StressThresholdConfig;
  updateThresholds: (config: StressThresholdConfig) => void;
  privacy: {
    storeRawVideo: boolean;
    storeNumericalFeatures: boolean;
    storeStressScores: boolean;
    storePhysiologicalData: boolean;
    storeExplainability: boolean;
    anonymizeIdsInLiveView: boolean;
    retentionDays: number;
  };
  updatePrivacy: (settings: Partial<SettingsContextType['privacy']>) => void;
  orgName: string;
  setOrgName: (name: string) => void;
  activeBuilding: string;
  setActiveBuilding: (building: string) => void;
}

const SettingsContext = createContext<SettingsContextType | undefined>(undefined);

export const SettingsProvider: React.FC<{ children: React.ReactNode }> = ({ children }) => {
  const [thresholds, setThresholds] = useState<StressThresholdConfig>(INITIAL_THRESHOLDS);
  const [orgName, setOrgName] = useState('Acme Enterprise HQ');
  const [activeBuilding, setActiveBuilding] = useState('Building A (Main Office)');
  const [privacy, setPrivacy] = useState({
    storeRawVideo: false,
    storeNumericalFeatures: true,
    storeStressScores: true,
    storePhysiologicalData: true,
    storeExplainability: true,
    anonymizeIdsInLiveView: true,
    retentionDays: 30,
  });

  const updateThresholds = (config: StressThresholdConfig) => {
    setThresholds(config);
  };

  const updatePrivacy = (updates: Partial<typeof privacy>) => {
    setPrivacy(prev => ({ ...prev, ...updates }));
  };

  return (
    <SettingsContext.Provider
      value={{
        thresholds,
        updateThresholds,
        privacy,
        updatePrivacy,
        orgName,
        setOrgName,
        activeBuilding,
        setActiveBuilding,
      }}
    >
      {children}
    </SettingsContext.Provider>
  );
};

export const useSettings = () => {
  const context = useContext(SettingsContext);
  if (!context) {
    throw new Error('useSettings must be used within a SettingsProvider');
  }
  return context;
};
