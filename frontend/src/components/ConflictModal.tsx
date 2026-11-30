import React from 'react';
import { X, AlertTriangle, ShieldAlert, CheckCircle2, ArrowRight } from 'lucide-react';
import { ConflictItem } from '../types';

interface ConflictModalProps {
  isOpen: boolean;
  onClose: () => void;
  conflicts: ConflictItem[];
  warnings: string[];
}

export const ConflictModal: React.FC<ConflictModalProps> = ({
  isOpen,
  onClose,
  conflicts,
  warnings
}) => {
  if (!isOpen) return null;

  return (
    <div className="fixed inset-0 z-50 flex items-center justify-center p-4 bg-black/70 backdrop-blur-sm animate-fade-in">
      <div className="bg-slate-900 border border-slate-800 rounded-2xl w-full max-w-3xl max-h-[85vh] flex flex-col shadow-2xl overflow-hidden">
        {/* Header */}
        <div className="p-5 border-b border-slate-800 flex items-center justify-between bg-slate-950">
          <div className="flex items-center gap-3">
            <div className="w-9 h-9 rounded-xl bg-rose-500/10 border border-rose-500/30 flex items-center justify-center">
              <ShieldAlert className="w-5 h-5 text-rose-400" />
            </div>
            <div>
              <h2 className="text-lg font-bold text-white flex items-center gap-2">
                Scheduling Conflicts & Coverage Gaps
                <span className="text-xs px-2 py-0.5 rounded-full bg-rose-500/20 text-rose-300 font-bold border border-rose-500/30">
                  {conflicts.length} Gaps
                </span>
              </h2>
              <p className="text-xs text-slate-400">
                Actionable operational issues that need manager intervention or reassignment.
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

        {/* Body Content */}
        <div className="p-6 overflow-y-auto space-y-4 flex-1">
          {conflicts.length === 0 ? (
            <div className="text-center py-12">
              <CheckCircle2 className="w-12 h-12 text-emerald-400 mx-auto mb-3" />
              <h3 className="text-base font-bold text-white">All Coverage Requirements Satisfied!</h3>
              <p className="text-xs text-slate-400 mt-1 max-w-sm mx-auto">
                No hard conflicts or uncovered working shifts detected in this schedule horizon.
              </p>
            </div>
          ) : (
            <div className="space-y-3">
              {conflicts.map((c, idx) => (
                <div
                  key={idx}
                  className="bg-slate-950/80 border border-rose-900/40 rounded-xl p-4 hover:border-rose-700/60 transition"
                >
                  <div className="flex items-start justify-between gap-4">
                    <div>
                      <div className="flex items-center gap-2 mb-1">
                        <span className="px-2 py-0.5 rounded text-[10px] font-bold bg-rose-500/20 text-rose-300 border border-rose-500/30 uppercase">
                          {c.severity} Severity
                        </span>
                        <span className="text-xs text-slate-400 font-mono">
                          {c.date}
                        </span>
                      </div>
                      <h4 className="text-sm font-bold text-white">
                        {c.brand_name} • {c.process_name}
                      </h4>
                      <p className="text-xs text-rose-300/90 mt-1 font-medium">
                        {c.message}
                      </p>
                    </div>

                    <div className="text-right whitespace-nowrap">
                      <div className="text-[10px] text-slate-400 uppercase">Shortfall</div>
                      <div className="text-base font-bold text-rose-400">
                        {c.assigned_staff}/{c.required_staff} Staff
                      </div>
                    </div>
                  </div>

                  {/* Suggested Resolution */}
                  <div className="mt-3 pt-3 border-t border-slate-800 flex items-center gap-2 text-xs text-indigo-300 bg-indigo-500/5 px-3 py-2 rounded-lg">
                    <ArrowRight className="w-3.5 h-3.5 text-indigo-400 shrink-0" />
                    <span><strong>Suggested Action:</strong> {c.suggested_action}</span>
                  </div>
                </div>
              ))}
            </div>
          )}

          {/* Soft Warnings Section */}
          {warnings.length > 0 && (
            <div className="mt-6 pt-6 border-t border-slate-800">
              <h3 className="text-xs font-bold text-slate-400 uppercase tracking-wider mb-3 flex items-center gap-2">
                <AlertTriangle className="w-3.5 h-3.5 text-amber-400" />
                Operational Soft Warnings & Backup Reallocations ({warnings.length})
              </h3>
              <div className="space-y-2 max-h-48 overflow-y-auto">
                {warnings.map((w, idx) => (
                  <div
                    key={idx}
                    className="text-xs text-slate-300 bg-slate-800/60 border border-slate-700/60 px-3 py-2 rounded-lg font-mono"
                  >
                    {w}
                  </div>
                ))}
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
            Close Dashboard
          </button>
        </div>
      </div>
    </div>
  );
};
