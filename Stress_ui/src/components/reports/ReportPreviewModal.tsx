import React from 'react';
import { Modal } from '../common/Modal';
import { ReportItem } from '../../types';
import { Download, Printer, ShieldCheck, Sparkles, FileText, CheckCircle2 } from 'lucide-react';
import { StressBadge } from '../common/StressBadge';

interface ReportPreviewModalProps {
  isOpen: boolean;
  onClose: () => void;
  report: ReportItem | null;
}

export const ReportPreviewModal: React.FC<ReportPreviewModalProps> = ({
  isOpen,
  onClose,
  report,
}) => {
  if (!report) return null;

  const handlePrint = () => {
    window.print();
  };

  return (
    <Modal
      isOpen={isOpen}
      onClose={onClose}
      title="ReportLab Generated PDF Document Preview"
      subtitle={`Document Reference: ${report.reportCode}`}
      maxWidth="4xl"
    >
      <div className="space-y-6">
        {/* Top Action Ribbon */}
        <div className="flex items-center justify-between bg-slate-100/80 p-3 rounded-xl border border-slate-200 text-xs">
          <div className="flex items-center gap-2 text-slate-700">
            <FileText className="w-4 h-4 text-teal-600" />
            <span>Python Backend Engine: <code className="font-mono text-slate-900 font-semibold">reportlab.platypus PDF Engine v3.6</code></span>
          </div>

          <div className="flex items-center gap-2">
            <button
              onClick={handlePrint}
              className="px-3 py-1.5 bg-white hover:bg-slate-50 text-slate-700 border border-slate-300 rounded-lg font-medium flex items-center gap-1.5 transition-colors"
            >
              <Printer className="w-3.5 h-3.5" />
              <span>Print</span>
            </button>

            <button
              onClick={() => alert(`Simulating download for ${report.reportCode}.pdf (backend endpoint: /api/reports/${report.id}/download)`)}
              className="px-3 py-1.5 bg-teal-600 hover:bg-teal-700 text-white rounded-lg font-medium flex items-center gap-1.5 shadow-xs transition-colors"
            >
              <Download className="w-3.5 h-3.5" />
              <span>Download PDF</span>
            </button>
          </div>
        </div>

        {/* The Simulated PDF Paper Page */}
        <div className="bg-white border border-slate-300 shadow-md rounded-lg p-8 sm:p-12 text-slate-800 space-y-8 font-sans max-w-3xl mx-auto">
          {/* Header & Logo */}
          <div className="flex items-start justify-between border-b-2 border-slate-900 pb-6">
            <div>
              <div className="flex items-center gap-2">
                <div className="w-8 h-8 rounded-lg bg-teal-700 text-white font-bold flex items-center justify-center text-sm">
                  AP
                </div>
                <span className="text-xl font-black tracking-tight text-slate-900 uppercase">
                  AuraPulse Analytics
                </span>
              </div>
              <p className="text-xs text-slate-500 mt-1 font-medium">
                Enterprise Workplace Wellness & Non-Contact AI Stress Monitoring
              </p>
            </div>

            <div className="text-right text-xs space-y-0.5">
              <div className="font-mono font-bold text-slate-900">{report.reportCode}</div>
              <div className="text-slate-500">Date: {report.sessionDate}</div>
              <div className="text-slate-500">Status: {report.status}</div>
            </div>
          </div>

          {/* Metadata Grid */}
          <div className="grid grid-cols-2 sm:grid-cols-4 gap-4 p-4 bg-slate-50 rounded-lg border border-slate-200 text-xs">
            <div>
              <span className="text-slate-500 block text-[10px] uppercase font-semibold">Subject Identifier</span>
              <strong className="text-slate-900 font-mono text-sm">{report.anonymousId}</strong>
            </div>
            <div>
              <span className="text-slate-500 block text-[10px] uppercase font-semibold">Department</span>
              <strong className="text-slate-900">{report.department}</strong>
            </div>
            <div>
              <span className="text-slate-500 block text-[10px] uppercase font-semibold">Session Length</span>
              <strong className="text-slate-900">{report.durationMinutes} Minutes</strong>
            </div>
            <div>
              <span className="text-slate-500 block text-[10px] uppercase font-semibold">Camera Source</span>
              <strong className="text-slate-900">{report.cameraUsed}</strong>
            </div>
          </div>

          {/* Section 1: Executive Stress Evaluation */}
          <div className="space-y-3">
            <h4 className="text-xs uppercase font-bold text-slate-900 tracking-wider border-b border-slate-200 pb-1">
              1. Executive Stress Indicator Evaluation
            </h4>
            <div className="flex flex-col sm:flex-row sm:items-center justify-between gap-4 p-4 bg-slate-50 rounded-lg">
              <div>
                <span className="text-xs text-slate-500">Classification Outcome:</span>
                <div className="mt-1">
                  <StressBadge level={report.stressCategory} score={report.averageStressScore} size="lg" />
                </div>
              </div>
              <div className="text-xs text-slate-600 sm:max-w-xs leading-relaxed">
                {report.stressCategory === 'chronic' &&
                  'Longitudinal feature fusion identified sustained physiological and facial strain across the session.'}
                {report.stressCategory === 'acute' &&
                  'Moderate transient stress indicators detected with intermittent recovery periods.'}
                {report.stressCategory === 'normal' &&
                  'All physiological and behavioral indicators remained within balanced workplace baseline limits.'}
              </div>
            </div>
          </div>

          {/* Section 2: Physiological & Behavioral Metrics */}
          <div className="space-y-3">
            <h4 className="text-xs uppercase font-bold text-slate-900 tracking-wider border-b border-slate-200 pb-1">
              2. Extracted Feature Telemetry
            </h4>
            <table className="w-full text-xs text-left border border-slate-200 rounded-lg overflow-hidden">
              <thead className="bg-slate-100 text-slate-700 font-semibold">
                <tr>
                  <th className="p-2.5">Indicator</th>
                  <th className="p-2.5">Methodology</th>
                  <th className="p-2.5">Session Mean</th>
                  <th className="p-2.5">Reference Benchmark</th>
                </tr>
              </thead>
              <tbody className="divide-y divide-slate-200">
                <tr>
                  <td className="p-2.5 font-medium text-slate-900">Heart Rate (HR)</td>
                  <td className="p-2.5 text-slate-500">POS-rPPG Chrominance</td>
                  <td className="p-2.5 font-mono font-bold text-slate-800">{report.avgHeartRate} BPM</td>
                  <td className="p-2.5 text-slate-500">60 - 90 BPM</td>
                </tr>
                <tr>
                  <td className="p-2.5 font-medium text-slate-900">Heart Rate Variability (SDNN)</td>
                  <td className="p-2.5 text-slate-500">rPPG Peak-to-Peak SDNN</td>
                  <td className="p-2.5 font-mono font-bold text-slate-800">{report.avgHRV} ms</td>
                  <td className="p-2.5 text-slate-500">&gt; 50 ms (Normal)</td>
                </tr>
                <tr>
                  <td className="p-2.5 font-medium text-slate-900">Eye Aspect Ratio (EAR)</td>
                  <td className="p-2.5 text-slate-500">MediaPipe Eyelid 6-point</td>
                  <td className="p-2.5 font-mono font-bold text-slate-800">0.27</td>
                  <td className="p-2.5 text-slate-500">0.25 - 0.35</td>
                </tr>
                <tr>
                  <td className="p-2.5 font-medium text-slate-900">Head Pose Stability</td>
                  <td className="p-2.5 text-slate-500">solvePnP 3D Vector</td>
                  <td className="p-2.5 font-mono font-bold text-slate-800">3.4° variance</td>
                  <td className="p-2.5 text-slate-500">&lt; 5.0°</td>
                </tr>
              </tbody>
            </table>
          </div>

          {/* Section 3: Random Forest & SHAP Explainability Summary */}
          {report.hasShapSummary && (
            <div className="space-y-3">
              <h4 className="text-xs uppercase font-bold text-slate-900 tracking-wider border-b border-slate-200 pb-1">
                3. SHAP Explainability & Feature Contribution
              </h4>
              <p className="text-xs text-slate-600 leading-relaxed">
                The Random Forest ensemble based its score primarily on HRV parasympathetic withdrawal (+0.28 impact) and elevated blink rate (+0.21 impact), while 3D head pose stability provided a dampening baseline effect (-0.08 impact).
              </p>
            </div>
          )}

          {/* Footer Disclaimer */}
          <div className="pt-6 border-t border-slate-200 text-[10px] text-slate-400 space-y-1">
            <div className="flex items-center gap-1.5 font-semibold text-slate-600">
              <ShieldCheck className="w-3.5 h-3.5 text-teal-600" />
              <span>Research & Monitoring Disclaimer</span>
            </div>
            <p className="leading-normal">
              This system provides AI-based stress-related indicators for workplace wellness monitoring and research purposes. It is not a medical diagnostic system and should not be used alone for employment, disciplinary, or clinical decisions.
            </p>
          </div>
        </div>
      </div>
    </Modal>
  );
};
