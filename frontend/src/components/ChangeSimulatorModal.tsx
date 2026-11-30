import React, { useState } from 'react';
import {
  X,
  SlidersHorizontal,
  AlertTriangle,
  ShieldAlert,
  ArrowRight,
  Users,
  CheckCircle2,
  Sparkles,
  UserCheck
} from 'lucide-react';
import { EmployeeSchedule, SimulateChangeResponse } from '../types';
import { api } from '../services/api';

interface ChangeSimulatorModalProps {
  isOpen: boolean;
  onClose: () => void;
  employees: EmployeeSchedule[];
  dates: string[];
}

export const ChangeSimulatorModal: React.FC<ChangeSimulatorModalProps> = ({
  isOpen,
  onClose,
  employees,
  dates
}) => {
  const [selectedEmpId, setSelectedEmpId] = useState<number>(employees[1]?.id || employees[0]?.id || 1);
  const [selectedDate, setSelectedDate] = useState<string>(dates[0] || '2026-11-16');
  const [changeType, setChangeType] = useState<string>('leave');
  const [reason, setReason] = useState<string>('Unplanned Medical Emergency');
  const [isLoading, setIsLoading] = useState(false);
  const [result, setResult] = useState<SimulateChangeResponse | null>(null);

  if (!isOpen) return null;

  const handleSimulate = async () => {
    setIsLoading(true);
    try {
      const res = await api.simulateChange(selectedEmpId, selectedDate, changeType, reason);
      setResult(res);
    } catch (err: any) {
      alert(`Simulation error: ${err.response?.data?.detail || err.message}`);
    } finally {
      setIsLoading(false);
    }
  };

  const selectedEmp = employees.find((e) => e.id === selectedEmpId);

  return (
    <div className="fixed inset-0 z-50 flex items-center justify-center p-4 bg-black/75 backdrop-blur-sm animate-fade-in">
      <div className="bg-slate-900 border border-slate-800 rounded-2xl w-full max-w-2xl max-h-[90vh] flex flex-col shadow-2xl overflow-hidden">
        {/* Header */}
        <div className="p-5 border-b border-slate-800 flex items-center justify-between bg-slate-950">
          <div className="flex items-center gap-3">
            <div className="w-10 h-10 rounded-xl bg-violet-500/10 border border-violet-500/30 flex items-center justify-center">
              <SlidersHorizontal className="w-5 h-5 text-violet-400" />
            </div>
            <div>
              <h2 className="text-lg font-bold text-white flex items-center gap-2">
                What-If Change Simulator
                <span className="text-[10px] px-2 py-0.5 rounded-full bg-violet-500/20 text-violet-300 font-bold border border-violet-500/30">
                  Requirement F
                </span>
              </h2>
              <p className="text-xs text-slate-400">
                Simulate employee leaves or availability shifts and evaluate instant coverage impact.
              </p>
            </div>
          </div>
          <button
            onClick={onClose}
            className="p-1.5 rounded-lg text-slate-400 hover:text-white hover:bg-slate-800 transition cursor-pointer"
          >
            <X className="w-5 h-5" />
          </button>
        </div>

        {/* Form Controls */}
        <div className="p-6 overflow-y-auto space-y-5 flex-1">
          <div className="grid grid-cols-1 sm:grid-cols-2 gap-4">
            <div>
              <label className="block text-xs font-semibold text-slate-300 uppercase tracking-wider mb-1.5">
                Team Member
              </label>
              <select
                value={selectedEmpId}
                onChange={(e) => setSelectedEmpId(Number(e.target.value))}
                className="w-full bg-slate-800 text-slate-100 text-sm px-3.5 py-2.5 rounded-lg border border-slate-700 focus:outline-none focus:border-indigo-500 cursor-pointer"
              >
                {employees.map((e) => (
                  <option key={e.id} value={e.id}>
                    {e.full_name} ({e.employee_code}) - {e.assigned_brands[0]?.brand_name || 'Floater'}
                  </option>
                ))}
              </select>
              <span className="text-[11px] text-slate-400 mt-1 block">
                {selectedEmp?.assigned_brands.length === 4
                  ? '✨ Sole dedicated specialist (1:1 brand mapping)'
                  : 'Multi-resource team member'}
              </span>
            </div>

            <div>
              <label className="block text-xs font-semibold text-slate-300 uppercase tracking-wider mb-1.5">
                Target Date
              </label>
              <select
                value={selectedDate}
                onChange={(e) => setSelectedDate(e.target.value)}
                className="w-full bg-slate-800 text-slate-100 text-sm px-3.5 py-2.5 rounded-lg border border-slate-700 focus:outline-none focus:border-indigo-500 cursor-pointer"
              >
                {dates.map((d) => (
                  <option key={d} value={d}>
                    {d} ({new Date(d).toLocaleDateString('en-US', { weekday: 'short' })})
                  </option>
                ))}
              </select>
            </div>

            <div>
              <label className="block text-xs font-semibold text-slate-300 uppercase tracking-wider mb-1.5">
                Change Event
              </label>
              <select
                value={changeType}
                onChange={(e) => setChangeType(e.target.value)}
                className="w-full bg-slate-800 text-slate-100 text-sm px-3.5 py-2.5 rounded-lg border border-slate-700 focus:outline-none focus:border-indigo-500 cursor-pointer"
              >
                <option value="leave">Approved Unplanned Leave</option>
                <option value="unavailable">Marked Unavailable (Medical/Personal)</option>
              </select>
            </div>

            <div>
              <label className="block text-xs font-semibold text-slate-300 uppercase tracking-wider mb-1.5">
                Reason / Note
              </label>
              <input
                type="text"
                value={reason}
                onChange={(e) => setReason(e.target.value)}
                placeholder="Reason for change..."
                className="w-full bg-slate-800 text-slate-100 text-sm px-3.5 py-2.5 rounded-lg border border-slate-700 focus:outline-none focus:border-indigo-500"
              />
            </div>
          </div>

          <div className="flex justify-end">
            <button
              onClick={handleSimulate}
              disabled={isLoading}
              className="flex items-center gap-2 px-5 py-2.5 rounded-lg bg-gradient-to-r from-violet-600 to-indigo-600 hover:from-violet-700 hover:to-indigo-700 text-white font-medium text-sm shadow-lg shadow-violet-600/20 transition cursor-pointer disabled:opacity-50"
            >
              <Sparkles className={`w-4 h-4 ${isLoading ? 'animate-spin' : ''}`} />
              {isLoading ? 'Simulating Impact...' : 'Evaluate Impact'}
            </button>
          </div>

          {/* Simulation Output Card */}
          {result && (
            <div className="mt-4 pt-4 border-t border-slate-800 space-y-4">
              <div
                className={`p-4 rounded-xl border ${
                  result.severity === 'CRITICAL'
                    ? 'bg-rose-950/40 border-rose-800/80 text-rose-200'
                    : result.severity === 'MEDIUM'
                    ? 'bg-amber-950/40 border-amber-800/80 text-amber-200'
                    : 'bg-emerald-950/40 border-emerald-800/80 text-emerald-200'
                }`}
              >
                <div className="flex items-center justify-between gap-3 mb-2">
                  <div className="flex items-center gap-2">
                    <ShieldAlert className="w-5 h-5 text-rose-400" />
                    <span className="font-bold text-sm tracking-wide">
                      {result.severity} SEVERITY IMPACT
                    </span>
                  </div>
                  <span className="text-xs px-2.5 py-0.5 rounded-full bg-slate-900/80 font-mono">
                    {result.date}
                  </span>
                </div>

                <p className="text-sm font-medium leading-relaxed mb-3">
                  {result.analysis}
                </p>

                <div className="grid grid-cols-2 gap-3 text-xs pt-3 border-t border-slate-800/60">
                  <div>
                    <span className="text-slate-400">Affected Client Brand:</span>{' '}
                    <strong className="text-white">{result.affected_brand || 'None'}</strong>
                  </div>
                  <div>
                    <span className="text-slate-400">Brand Staffing Model:</span>{' '}
                    <strong className="text-white">
                      {result.is_single_resource_brand ? '80% Dedicated (1:1)' : 'Multi-Resource Team'}
                    </strong>
                  </div>
                </div>
              </div>

              {/* Recommended Action & Pod Backups */}
              <div className="bg-slate-950 p-4 rounded-xl border border-slate-800 space-y-3">
                <div className="flex items-start gap-2.5 text-xs text-indigo-300">
                  <ArrowRight className="w-4 h-4 text-indigo-400 shrink-0 mt-0.5" />
                  <div>
                    <span className="font-bold text-white uppercase tracking-wider block mb-0.5">
                      Resolution Recommendation
                    </span>
                    {result.recommended_action}
                  </div>
                </div>

                {result.available_pod_backups.length > 0 && (
                  <div className="mt-3 pt-3 border-t border-slate-800">
                    <div className="text-xs font-semibold text-slate-300 mb-2 flex items-center gap-1.5">
                      <Users className="w-3.5 h-3.5 text-violet-400" />
                      Candidate Replacements in Same Pod:
                    </div>
                    <div className="grid grid-cols-1 sm:grid-cols-2 gap-2">
                      {result.available_pod_backups.map((bk) => (
                        <div
                          key={bk.id}
                          className="bg-slate-800/80 border border-slate-700/80 p-2.5 rounded-lg flex items-center justify-between"
                        >
                          <div>
                            <div className="text-xs font-bold text-white flex items-center gap-1">
                              <UserCheck className="w-3 h-3 text-emerald-400" />
                              {bk.full_name}
                            </div>
                            <div className="text-[10px] text-slate-400 font-mono">
                              {bk.employee_code} • {bk.status}
                            </div>
                          </div>
                        </div>
                      ))}
                    </div>
                  </div>
                )}
              </div>
            </div>
          )}
        </div>

        {/* Footer */}
        <div className="p-4 border-t border-slate-800 bg-slate-950 flex justify-end">
          <button
            onClick={onClose}
            className="px-4 py-2 rounded-lg bg-slate-800 hover:bg-slate-700 text-slate-200 text-xs font-semibold transition cursor-pointer"
          >
            Close Simulator
          </button>
        </div>
      </div>
    </div>
  );
};
