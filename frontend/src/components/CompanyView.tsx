import React, { useState } from 'react';
import { Search, Star, Filter } from 'lucide-react';
import { EmployeeSchedule, HolidayInfo } from '../types';

interface CompanyViewProps {
  dates: string[];
  employees: EmployeeSchedule[];
  holidays: HolidayInfo[];
  pods: Array<{ id: number; name: string }>;
}

export const CompanyView: React.FC<CompanyViewProps> = ({
  dates,
  employees,
  holidays,
  pods
}) => {
  const [search, setSearch] = useState('');
  const [selectedPod, setSelectedPod] = useState<number | 'all'>('all');

  // Filter employees
  const filteredEmployees = employees.filter((emp) => {
    const matchesSearch =
      emp.full_name.toLowerCase().includes(search.toLowerCase()) ||
      emp.employee_code.toLowerCase().includes(search.toLowerCase());
    const matchesPod = selectedPod === 'all' || emp.pod_id === selectedPod;
    return matchesSearch && matchesPod;
  });

  const holidayDateMap = new Map<string, string>();
  holidays.forEach((h) => holidayDateMap.set(h.date, h.name));

  const renderStatusCell = (statusInfo: any, dateStr: string) => {
    if (!statusInfo) return <div className="text-slate-600">-</div>;

    const isHoliday = holidayDateMap.has(dateStr);

    // Shared interactive class for hover & cursor
    const interactiveClass = "cursor-pointer hover:scale-105 transition-transform";

    switch (statusInfo.status) {
      case 'working':
        return (
          <div
            title={`${statusInfo.label} (${statusInfo.process || 'General'})`}
            className={`w-full h-8 px-1 flex flex-col justify-center items-center rounded bg-indigo-500/20 text-indigo-200 border border-indigo-500/30 text-[10px] font-semibold truncate hover:bg-indigo-500/30 ${interactiveClass}`}
            onClick={() => console.log('Working cell clicked', statusInfo, dateStr)}
          >
            <span className="truncate w-full text-center leading-tight">
              {statusInfo.label.split(' ')[0]}
            </span>
            <span className="text-[8px] text-indigo-400 font-normal truncate">
              {statusInfo.process ? statusInfo.process.split(' ')[0] : 'Work'}
            </span>
          </div>
        );
      case 'weekly_off':
        return (
          <div
            title="Scheduled Weekly Off"
            className={`w-full h-8 flex items-center justify-center rounded bg-slate-800/80 text-slate-400 text-[10px] font-medium border border-slate-700/60 ${interactiveClass}`}
            onClick={() => console.log('Weekly off clicked', statusInfo, dateStr)}
          >
            OFF
          </div>
        );
      case 'leave':
        return (
          <div
            title={`Approved Leave: ${statusInfo.label}`}
            className={`w-full h-8 flex items-center justify-center rounded bg-amber-500/20 text-amber-300 text-[10px] font-medium border border-amber-500/30 ${interactiveClass}`}
            onClick={() => console.log('Leave clicked', statusInfo, dateStr)}
          >
            LEAVE
          </div>
        );
      case 'holiday':
        return (
          <div
            title={`Public Holiday: ${holidayDateMap.get(dateStr) || 'Holiday'}`}
            className={`w-full h-8 flex items-center justify-center rounded bg-purple-500/20 text-purple-300 text-[10px] font-medium border border-purple-500/30 ${interactiveClass}`}
            onClick={() => console.log('Holiday clicked', statusInfo, dateStr)}
          >
            HOL
          </div>
        );
      case 'standby':
      default:
        return (
          <div
            title="Available / Unassigned Standby"
            className={`w-full h-8 flex items-center justify-center rounded bg-emerald-500/10 text-emerald-300/70 text-[9px] border border-emerald-500/20 ${interactiveClass}`}
            onClick={() => console.log('Standby clicked', statusInfo, dateStr)}
          >
            STANDBY
          </div>
        );
    }
  };

  return (
    <div className="space-y-4">
      {/* Top Filter Bar & Legend */}
      <div className="flex flex-wrap items-center justify-between gap-4 bg-slate-900/60 p-3 rounded-xl border border-slate-800">
        <div className="flex items-center gap-3">
          <div className="relative">
            <Search className="w-4 h-4 text-slate-400 absolute left-3 top-2.5" />
            <input
              type="text"
              placeholder="Search employee or code..."
              value={search}
              onChange={(e) => setSearch(e.target.value)}
              className="bg-slate-800 text-slate-200 pl-9 pr-3 py-1.5 rounded-lg text-sm border border-slate-700 focus:outline-none focus:border-indigo-500 w-64"
            />
          </div>

          <div className="flex items-center gap-2">
            <Filter className="w-4 h-4 text-slate-400" />
            <select
              value={selectedPod}
              onChange={(e) => setSelectedPod(e.target.value === 'all' ? 'all' : Number(e.target.value))}
              aria-label="Filter by operational pod"
              className="bg-slate-800 text-slate-200 px-3 py-1.5 rounded-lg text-sm border border-slate-700 focus:outline-none focus:border-indigo-500 cursor-pointer"
            >
              <option value="all">All Operational Pods (5)</option>
              {pods.map((p) => (
                <option key={p.id} value={p.id}>
                  {p.name}
                </option>
              ))}
            </select>
          </div>
        </div>

        {/* Legend */}
        <div className="flex items-center flex-wrap gap-3 text-xs text-slate-300">
          <div className="flex items-center gap-1.5">
            <span className="w-3 h-3 rounded bg-indigo-500/40 border border-indigo-500/60"></span>
            <span>Working</span>
          </div>
          <div className="flex items-center gap-1.5">
            <span className="w-3 h-3 rounded bg-slate-800 border border-slate-700"></span>
            <span>Weekly Off</span>
          </div>
          <div className="flex items-center gap-1.5">
            <span className="w-3 h-3 rounded bg-amber-500/30 border border-amber-500/60"></span>
            <span>Approved Leave</span>
          </div>
          <div className="flex items-center gap-1.5">
            <span className="w-3 h-3 rounded bg-purple-500/30 border border-purple-500/60"></span>
            <span>Public Holiday</span>
          </div>
          <div className="flex items-center gap-1.5">
            <span className="w-3 h-3 rounded bg-emerald-500/20 border border-emerald-500/40"></span>
            <span>Standby Backup</span>
          </div>
        </div>
      </div>

      {/* Main Grid Table */}
      <div className="bg-slate-900 border border-slate-800 rounded-xl overflow-hidden shadow-xl">
        <div className="overflow-x-auto max-h-[70vh]">
          <table className="w-full text-left border-collapse text-xs">
            <thead className="bg-slate-950 sticky top-0 z-20 shadow-md">
              <tr className="border-b border-slate-800">
                <th className="p-3 font-semibold text-slate-300 sticky left-0 bg-slate-950 z-30 min-w-[220px] border-r border-slate-800">
                  Employee ({filteredEmployees.length})
                </th>
                {dates.map((d) => {
                  const dateObj = new Date(d);
                  const dayName = dateObj.toLocaleDateString('en-US', { weekday: 'short' });
                  const dayNum = dateObj.getDate();
                  const isWeekend = dayName === 'Sun';
                  const isHoliday = holidayDateMap.has(d);

                  return (
                    <th
                      key={d}
                      className={`p-2 font-medium text-center min-w-[58px] border-r border-slate-800/60 ${
                        isHoliday
                          ? 'bg-purple-950/40 text-purple-300'
                          : isWeekend
                          ? 'bg-slate-900/80 text-rose-300'
                          : 'text-slate-300'
                      }`}
                    >
                      <div className="text-[10px] uppercase font-bold">{dayName}</div>
                      <div className="text-xs">{dayNum}</div>
                    </th>
                  );
                })}
              </tr>
            </thead>
            <tbody className="divide-y divide-slate-800/60">
              {filteredEmployees.map((emp) => (
                <tr key={emp.id} className="hover:bg-slate-800/40 transition">
                  {/* Sticky Employee Details */}
                  <td className="p-3 sticky left-0 bg-slate-900/95 z-10 border-r border-slate-800 backdrop-blur-sm">
                    <div className="flex items-center justify-between">
                      <div>
                        <div className="font-medium text-slate-100 flex items-center gap-1.5">
                          {emp.full_name}
                          {emp.is_pod_lead && (
                            <span
                              title="Pod Lead"
                              className="px-1.5 py-0.5 rounded text-[9px] bg-amber-500/20 text-amber-300 font-bold border border-amber-500/30 flex items-center gap-0.5"
                            >
                              <Star className="w-2.5 h-2.5 fill-amber-300" /> LEAD
                            </span>
                          )}
                        </div>
                        <div className="text-[11px] text-slate-400 font-mono">
                          {emp.employee_code} • {emp.pod_name.split(' ')[0]}
                        </div>
                      </div>
                    </div>
                  </td>

                  {/* Daily Status Cells */}
                  {dates.map((d) => (
                    <td
                      key={d}
                      className="p-1 border-r border-slate-800/40 text-center align-middle"
                    >
                      {renderStatusCell(emp.days[d], d)}
                    </td>
                  ))}
                </tr>
              ))}
            </tbody>
          </table>
        </div>
      </div>
    </div>
  );
};
