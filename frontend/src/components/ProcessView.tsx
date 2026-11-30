import React, { useState } from 'react';
import { Layers, Headphones, ShoppingCart, Truck, HeartHandshake } from 'lucide-react';
import { EmployeeSchedule, ProcessInfo } from '../types';

interface ProcessViewProps {
  dates: string[];
  employees: EmployeeSchedule[];
  processes: ProcessInfo[];
}

export const ProcessView: React.FC<ProcessViewProps> = ({
  dates,
  employees,
  processes
}) => {
  const [activeProcessId, setActiveProcessId] = useState<number>(processes[0]?.id || 1);

  const getProcessIcon = (name: string) => {
    if (name.includes('Customer Support')) return <Headphones className="w-4 h-4 text-indigo-400" />;
    if (name.includes('Abandoned Cart')) return <ShoppingCart className="w-4 h-4 text-amber-400" />;
    if (name.includes('NDR')) return <Truck className="w-4 h-4 text-emerald-400" />;
    return <HeartHandshake className="w-4 h-4 text-rose-400" />;
  };

  const activeProcess = processes.find((p) => p.id === activeProcessId) || processes[0];

  // Find employees that work on this process
  const relevantEmployees = employees.filter((emp) =>
    emp.assigned_brands.some((b) => b.process_id === activeProcessId)
  );

  return (
    <div className="space-y-6">
      {/* Process Selector Badges */}
      <div className="grid grid-cols-1 sm:grid-cols-2 md:grid-cols-4 gap-3">
        {processes.map((proc) => {
          const isSelected = proc.id === activeProcessId;
          const assignedCount = employees.filter((e) =>
            e.assigned_brands.some((b) => b.process_id === proc.id)
          ).length;

          return (
            <button
              key={proc.id}
              onClick={() => setActiveProcessId(proc.id)}
              className={`text-left p-4 rounded-xl border transition-all cursor-pointer ${
                isSelected
                  ? 'bg-indigo-600/15 border-indigo-500 shadow-lg shadow-indigo-500/10'
                  : 'bg-slate-900/60 border-slate-800 hover:border-slate-700 hover:bg-slate-800/40'
              }`}
            >
              <div className="flex items-center justify-between mb-2">
                {getProcessIcon(proc.name)}
                <span className="text-xs px-2 py-0.5 rounded bg-slate-800 text-slate-300 font-mono">
                  {assignedCount} Staff
                </span>
              </div>
              <div className="text-sm font-semibold text-white">{proc.name}</div>
            </button>
          );
        })}
      </div>

      {/* Process Header */}
      {activeProcess && (
        <div className="bg-slate-900 border border-slate-800 rounded-xl p-4 flex items-center justify-between">
          <div className="flex items-center gap-3">
            {getProcessIcon(activeProcess.name)}
            <div>
              <h2 className="text-lg font-bold text-white">{activeProcess.name}</h2>
              <p className="text-xs text-slate-400">
                Staffing and shift allocations for this specific operational workflow across all client brands.
              </p>
            </div>
          </div>
          <div className="text-xs text-slate-300 bg-slate-800/80 px-3 py-1.5 rounded-lg border border-slate-700">
            Total Allocated Specialists: <strong>{relevantEmployees.length}</strong>
          </div>
        </div>
      )}

      {/* Staff Grid for this Process */}
      <div className="bg-slate-900 border border-slate-800 rounded-xl overflow-hidden shadow-xl">
        <div className="overflow-x-auto max-h-[60vh]">
          <table className="w-full text-left border-collapse text-xs">
            <thead className="bg-slate-950 sticky top-0 z-20">
              <tr className="border-b border-slate-800">
                <th className="p-3 font-semibold text-slate-300 sticky left-0 bg-slate-950 z-30 min-w-[220px] border-r border-slate-800">
                  Staff Member & Brand
                </th>
                {dates.map((d) => {
                  const dayObj = new Date(d);
                  return (
                    <th key={d} className="p-2 text-center min-w-[55px] border-r border-slate-800 text-slate-300">
                      <div className="text-[10px] uppercase font-bold">{dayObj.toLocaleDateString('en-US', { weekday: 'short' })}</div>
                      <div className="text-xs">{dayObj.getDate()}</div>
                    </th>
                  );
                })}
              </tr>
            </thead>
            <tbody className="divide-y divide-slate-800/60">
              {relevantEmployees.map((emp) => {
                const brandAssignment = emp.assigned_brands.find((b) => b.process_id === activeProcessId);

                return (
                  <tr key={emp.id} className="hover:bg-slate-800/40 transition">
                    <td className="p-3 sticky left-0 bg-slate-900/95 z-10 border-r border-slate-800">
                      <div className="font-semibold text-slate-100">{emp.full_name}</div>
                      <div className="text-[11px] text-indigo-400 font-medium">
                        {brandAssignment ? brandAssignment.brand_name : 'Backup / Float'}
                      </div>
                    </td>

                    {dates.map((d) => {
                      const st = emp.days[d];
                      if (!st) return <td key={d} className="p-1 border-r border-slate-800/40 text-center">-</td>;

                      const isWorkingThisProc = st.status === 'working';

                      return (
                        <td key={d} className="p-1 border-r border-slate-800/40 text-center">
                          <div
                            className={`w-full h-7 flex items-center justify-center rounded text-[10px] font-medium ${
                              isWorkingThisProc
                                ? 'bg-indigo-500/20 text-indigo-300 border border-indigo-500/30'
                                : st.status === 'leave'
                                ? 'bg-amber-500/20 text-amber-300'
                                : st.status === 'weekly_off'
                                ? 'bg-slate-800 text-slate-500'
                                : 'bg-slate-800/40 text-slate-400'
                            }`}
                          >
                            {isWorkingThisProc ? 'ON' : st.status === 'leave' ? 'LEAVE' : 'OFF'}
                          </div>
                        </td>
                      );
                    })}
                  </tr>
                );
              })}
            </tbody>
          </table>
        </div>
      </div>
    </div>
  );
};
