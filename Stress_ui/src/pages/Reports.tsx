import React, { useState, useEffect } from 'react';
import {
  FileText,
  Plus,
  Download,
  Printer,
  Search,
  Eye,
  CheckCircle2,
  Calendar,
  Shield
} from 'lucide-react';
import { api } from '../services/api';
import { ReportItem } from '../types';
import { StressBadge } from '../components/common/StressBadge';
import { ReportPreviewModal } from '../components/reports/ReportPreviewModal';
import { Modal } from '../components/common/Modal';

export const Reports: React.FC = () => {
  const [reports, setReports] = useState<ReportItem[]>([]);
  const [previewReport, setPreviewReport] = useState<ReportItem | null>(null);
  const [generateModalOpen, setGenerateModalOpen] = useState(false);
  const [searchQuery, setSearchQuery] = useState('');

  const [formData, setFormData] = useState({
    department: 'Engineering',
    dateRange: 'Today',
    includeShap: true,
  });

  useEffect(() => {
    api.getReports().then(setReports);
  }, []);

  const handleGenerateReport = async (e: React.FormEvent) => {
    e.preventDefault();
    const newReport = await api.generateReport(formData);
    setReports((prev) => [newReport, ...prev]);
    setGenerateModalOpen(false);
    setPreviewReport(newReport);
  };

  const filteredReports = reports.filter(
    (r) =>
      r.reportCode.toLowerCase().includes(searchQuery.toLowerCase()) ||
      r.anonymousId.toLowerCase().includes(searchQuery.toLowerCase()) ||
      r.department.toLowerCase().includes(searchQuery.toLowerCase())
  );

  return (
    <div className="space-y-6">
      {/* Top Banner & Generation Button */}
      <div className="bg-white p-5 rounded-2xl border border-slate-200/80 shadow-xs flex flex-col sm:flex-row sm:items-center justify-between gap-4">
        <div>
          <h1 className="text-xl font-bold tracking-tight text-slate-900">
            Reports
          </h1>
          <p className="text-xs text-slate-500 mt-0.5">
            Generated monitoring reports archive.
          </p>
        </div>

        <button
          onClick={() => setGenerateModalOpen(true)}
          className="px-3.5 py-2 bg-teal-600 hover:bg-teal-700 text-white rounded-lg text-xs font-semibold shadow-xs flex items-center gap-1.5 transition-colors"
        >
          <Plus className="w-3.5 h-3.5" />
          <span>Generate Report</span>
        </button>
      </div>

      {/* Search & Counter */}
      <div className="bg-white p-4 rounded-xl border border-slate-200/80 shadow-xs flex flex-wrap items-center justify-between gap-3 text-xs">
        <div className="relative w-64 sm:w-80">
          <Search className="w-3.5 h-3.5 text-slate-400 absolute left-3 top-1/2 -translate-y-1/2" />
          <input
            type="text"
            placeholder="Search report name or department..."
            value={searchQuery}
            onChange={(e) => setSearchQuery(e.target.value)}
            className="w-full pl-8 pr-3 py-1.5 text-xs bg-slate-50 border border-slate-200 rounded-lg focus:outline-hidden focus:bg-white focus:border-teal-500"
          />
        </div>

        <div className="text-slate-500 font-mono text-[11px]">
          {filteredReports.length} Reports Available
        </div>
      </div>

      {/* Reports Table */}
      <div className="bg-white rounded-2xl border border-slate-200/80 shadow-xs overflow-hidden">
        <div className="overflow-x-auto">
          <table className="w-full text-left text-xs">
            <thead className="bg-slate-50 text-slate-600 font-semibold border-b border-slate-200 uppercase tracking-wider text-[10px]">
              <tr>
                <th className="py-3 px-4">Report Name & Date</th>
                <th className="py-3 px-4">Target Scope</th>
                <th className="py-3 px-4">Session Length</th>
                <th className="py-3 px-4">Stress Indicator Outcome</th>
                <th className="py-3 px-4">Physiological Means</th>
                <th className="py-3 px-4">Status</th>
                <th className="py-3 px-4 text-right">Actions</th>
              </tr>
            </thead>
            <tbody className="divide-y divide-slate-100 font-medium">
              {filteredReports.map((rpt) => (
                <tr key={rpt.id} className="hover:bg-slate-50/80 transition-colors">
                  <td className="py-3 px-4">
                    <div className="flex items-center gap-2.5">
                      <div className="w-8 h-8 rounded-lg bg-teal-50 border border-teal-200/60 text-teal-800 flex items-center justify-center shrink-0">
                        <FileText className="w-4 h-4" />
                      </div>
                      <div>
                        <div className="font-mono font-bold text-slate-900">{rpt.reportCode}</div>
                        <div className="text-[10px] text-slate-400">{rpt.sessionDate}</div>
                      </div>
                    </div>
                  </td>

                  <td className="py-3 px-4">
                    <div className="font-semibold text-slate-800">{rpt.anonymousId}</div>
                    <div className="text-[10px] text-slate-500">{rpt.department}</div>
                  </td>

                  <td className="py-3 px-4 text-slate-700 font-mono">
                    {rpt.durationMinutes} Minutes
                  </td>

                  <td className="py-3 px-4">
                    <StressBadge
                      level={rpt.stressCategory}
                      score={rpt.averageStressScore}
                      size="sm"
                    />
                  </td>

                  <td className="py-3 px-4 font-mono text-slate-700">
                    <div>{rpt.avgHeartRate} BPM (HR)</div>
                    <div className="text-[10px] text-teal-700">{rpt.avgHRV} ms (HRV)</div>
                  </td>

                  <td className="py-3 px-4">
                    <span className="px-2 py-0.5 rounded-full bg-emerald-50 text-emerald-700 border border-emerald-200 text-[10px] font-semibold">
                      {rpt.status}
                    </span>
                  </td>

                  <td className="py-3 px-4 text-right space-x-1.5">
                    <button
                      onClick={() => setPreviewReport(rpt)}
                      className="px-2.5 py-1 text-xs font-semibold text-teal-600 hover:text-teal-700 hover:bg-teal-50 rounded-lg inline-flex items-center gap-1 transition-colors"
                    >
                      <Eye className="w-3.5 h-3.5" />
                      <span>Preview PDF</span>
                    </button>
                  </td>
                </tr>
              ))}
            </tbody>
          </table>
        </div>
      </div>

      {/* Generate Modal */}
      <Modal
        isOpen={generateModalOpen}
        onClose={() => setGenerateModalOpen(false)}
        title="Generate Workplace Summary Report"
        subtitle="Invokes backend Python report generation API"
      >
        <form onSubmit={handleGenerateReport} className="space-y-4 text-xs">
          <div>
            <label className="font-semibold text-slate-700 block mb-1">Target Department Scope</label>
            <select
              value={formData.department}
              onChange={(e) => setFormData({ ...formData, department: e.target.value })}
              className="w-full px-3 py-2 bg-slate-50 border border-slate-300 rounded-lg focus:outline-hidden focus:border-teal-500 text-slate-900"
            >
              <option value="All Departments">All Departments (Enterprise Aggregate)</option>
              <option value="Engineering">Engineering & Development</option>
              <option value="Human Resources">Human Resources</option>
              <option value="Product & Design">Product & Design</option>
              <option value="Operations">Operations</option>
            </select>
          </div>

          <div>
            <label className="font-semibold text-slate-700 block mb-1">Date Window</label>
            <select
              value={formData.dateRange}
              onChange={(e) => setFormData({ ...formData, dateRange: e.target.value })}
              className="w-full px-3 py-2 bg-slate-50 border border-slate-300 rounded-lg focus:outline-hidden focus:border-teal-500 text-slate-900"
            >
              <option value="Today">Today (Current Active Session)</option>
              <option value="Last 7 Days">Last 7 Days</option>
              <option value="Last 30 Days">Last 30 Days</option>
            </select>
          </div>

          <div className="p-3 bg-slate-50 rounded-xl border border-slate-200/80">
            <label className="flex items-center gap-2 cursor-pointer font-medium text-slate-700">
              <input
                type="checkbox"
                checked={formData.includeShap}
                onChange={(e) => setFormData({ ...formData, includeShap: e.target.checked })}
                className="rounded border-slate-300 text-teal-600 focus:ring-teal-500"
              />
              <span>Include SHAP Feature Contribution Weights in Report</span>
            </label>
          </div>

          <div className="pt-4 border-t border-slate-200 flex items-center justify-end gap-2">
            <button
              type="button"
              onClick={() => setGenerateModalOpen(false)}
              className="px-4 py-2 bg-slate-100 hover:bg-slate-200 text-slate-700 font-medium rounded-lg transition-colors"
            >
              Cancel
            </button>
            <button
              type="submit"
              className="px-4 py-2 bg-teal-600 hover:bg-teal-700 text-white font-semibold rounded-lg shadow-xs transition-colors"
            >
              Generate Report
            </button>
          </div>
        </form>
      </Modal>

      {/* PDF Document Preview Modal */}
      <ReportPreviewModal
        isOpen={!!previewReport}
        onClose={() => setPreviewReport(null)}
        report={previewReport}
      />
    </div>
  );
};
