import React, { useState } from 'react';
import { ShieldCheck, Star, Users, Building2 } from 'lucide-react';
import { EmployeeSchedule, PodInfo } from '../types';

interface PodViewProps {
  dates: string[];
  employees: EmployeeSchedule[];
  pods: PodInfo[];
}

export const PodView: React.FC<PodViewProps> = ({ dates, employees, pods }) => {
  const [activePodId, setActivePodId] = useState<number>(pods[0]?.id || 1);

  const activePod = pods.find((p) => p.id === activePodId) || pods[0];
  const podMembers = employees.filter((e) => e.pod_id === activePodId);
  const podLead = podMembers.find((e) => e.is_pod_lead);

  // Collect unique brands handled by this pod
  const podBrands = Array.from(
    new Set(
      podMembers.flatMap((m) => m.assigned_brands.map((b) => b.brand_name))
    )
  );

  return (
    <div className="space-y-6">
      {/* Pod Selection Cards */}
      <div className="grid grid-cols-1 sm:grid-cols-2 md:grid-cols-5 gap-3">
        {pods.map((p) => {
          const members = employees.filter((e) => e.pod_id === p.id);
          const lead = members.find((e) => e.is_pod_lead);
          const isSelected = p.id === activePodId;

          return (
            <button
              key={p.id}
              onClick={() => setActivePodId(p.id)}
              className={`text-left p-3.5 rounded-xl border transition-all cursor-pointer ${
                isSelected
                  ? 'bg-indigo-600/15 border-indigo-500 shadow-lg shadow-indigo-500/10'
                  : 'bg-slate-900/60 border-slate-800 hover:border-slate-700 hover:bg-slate-800/40'
              }`}
            >
              <div className="flex items-center justify-between mb-2">
                <span className="text-xs font-bold text-indigo-400 uppercase tracking-wider">
                  {p.name.split(' ')[0]} {p.name.split(' ')[1]}
                </span>
                <span className="text-xs px-2 py-0.5 rounded bg-slate-800 text-slate-300 font-mono">
                  {members.length} Staff
                </span>
              </div>
              <div className="text-sm font-semibold text-white truncate">
                {p.name.replace(/Pod \w+ \((.*?)\)/, '$1')}
              </div>
              <div className="text-xs text-slate-400 mt-1 flex items-center gap-1 truncate">
                <Star className="w-3 h-3 text-amber-400 fill-amber-400" />
                Lead: {lead ? lead.full_name.split(' ')[0] : 'Unassigned'}
              </div>
            </button>
          );
        })}
      </div>

      {/* Pod Banner Header */}
      {activePod && (
        <div className="bg-slate-900 border border-slate-800 rounded-xl p-5 flex flex-wrap items-center justify-between gap-4">
          <div>
            <div className="flex items-center gap-2">
              <h2 className="text-xl font-bold text-white">{activePod.name}</h2>
              <span className="px-2.5 py-0.5 rounded-full bg-indigo-500/10 text-indigo-400 border border-indigo-500/20 text-xs font-semibold">
                Operational Pod
              </span>
            </div>
            <p className="text-xs text-slate-400 mt-1">
              Pod Lead oversees daily coverage, manages leave approvals, and coordinates backup coverage for dedicated brands.
            </p>
          </div>

          <div className="flex items-center gap-6 text-sm">
            <div className="flex items-center gap-2.5 bg-slate-800/60 px-3.5 py-2 rounded-lg border border-slate-700/60">
              <ShieldCheck className="w-4 h-4 text-amber-400" />
              <div>
                <div className="text-[10px] text-slate-400 uppercase font-bold">Pod Lead</div>
                <div className="font-semibold text-slate-200">
                  {podLead ? podLead.full_name : 'No lead'}
                </div>
              </div>
            </div>

            <div className="flex items-center gap-2.5 bg-slate-800/60 px-3.5 py-2 rounded-lg border border-slate-700/60">
              <Building2 className="w-4 h-4 text-violet-400" />
              <div>
                <div className="text-[10px] text-slate-400 uppercase font-bold">Brands Handled</div>
                <div className="font-semibold text-slate-200">
                  {podBrands.length > 0 ? podBrands.join(', ') : 'Cross-Pod Shared'}
                </div>
              </div>
            </div>
          </div>
        </div>
      )}

      {/* Pod Schedule Table */}
      <div className="bg-slate-900 border border-slate-800 rounded-xl overflow-hidden shadow-xl">
        <div className="overflow-x-auto max-h-[60vh]">
          <table className="w-full text-left border-collapse text-xs">
            <thead className="bg-slate-950 sticky top-0 z-20">
              <tr className="border-b border-slate-800">
                <th className="p-3 font-semibold text-slate-300 sticky left-0 bg-slate-950 z-30 min-w-[200px] border-r border-slate-800">
                  Pod Member ({podMembers.length})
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
              {podMembers.map((emp) => (
                <tr key={emp.id} className="hover:bg-slate-800/40 transition">
                  <td className="p-3 sticky left-0 bg-slate-900/95 z-10 border-r border-slate-800">
                    <div className="font-medium text-slate-100 flex items-center gap-1.5">
                      {emp.full_name}
                      {emp.is_pod_lead && (
                        <span className="px-1.5 py-0.5 rounded text-[9px] bg-amber-500/20 text-amber-300 font-bold border border-amber-500/30">
                          LEAD
                        </span>
                      )}
                    </div>
                    <div className="text-[11px] text-slate-400 font-mono">
                      {emp.employee_code}
                    </div>
                  </td>

                  {dates.map((d) => {
                    const st = emp.days[d];
                    if (!st) return <td key={d} className="p-1 border-r border-slate-800/40 text-center">-</td>;

                    let bgClass = 'bg-slate-800/60 text-slate-400';
                    let label = st.label;

                    if (st.status === 'working') {
                      bgClass = 'bg-indigo-500/20 text-indigo-300 border border-indigo-500/30';
                      label = st.label.split(' ')[0];
                    } else if (st.status === 'leave') {
                      bgClass = 'bg-amber-500/20 text-amber-300 border border-amber-500/30';
                      label = 'LEAVE';
                    } else if (st.status === 'weekly_off') {
                      bgClass = 'bg-slate-800 text-slate-400';
                      label = 'OFF';
                    } else if (st.status === 'holiday') {
                      bgClass = 'bg-purple-500/20 text-purple-300 border border-purple-500/30';
                      label = 'HOL';
                    }

                    return (
                      <td key={d} className="p-1 border-r border-slate-800/40 text-center">
                        <div className={`w-full h-7 flex items-center justify-center rounded text-[10px] font-medium truncate ${bgClass}`}>
                          {label}
                        </div>
                      </td>
                    );
                  })}
                </tr>
              ))}
            </tbody>
          </table>
        </div>
      </div>
    </div>
  );
};
