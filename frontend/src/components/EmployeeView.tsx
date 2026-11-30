import React, { useState } from 'react';
import { User, Star, Mail, Briefcase, Calendar, CheckCircle2, Clock } from 'lucide-react';
import { EmployeeSchedule, HolidayInfo } from '../types';

interface EmployeeViewProps {
  dates: string[];
  employees: EmployeeSchedule[];
  holidays: HolidayInfo[];
}

export const EmployeeView: React.FC<EmployeeViewProps> = ({
  dates,
  employees,
  holidays
}) => {
  const [selectedEmpId, setSelectedEmpId] = useState<number>(employees[0]?.id || 1);

  const emp = employees.find((e) => e.id === selectedEmpId) || employees[0];

  const holidayDateMap = new Map<string, string>();
  holidays.forEach((h) => holidayDateMap.set(h.date, h.name));

  if (!emp) return <div className="text-slate-400">No employees found.</div>;

  // Compute month stats
  let workCount = 0;
  let offCount = 0;
  let leaveCount = 0;

  dates.forEach((d) => {
    const st = emp.days[d]?.status;
    if (st === 'working') workCount++;
    else if (st === 'weekly_off') offCount++;
    else if (st === 'leave') leaveCount++;
  });

  return (
    <div className="space-y-6">
      {/* Top Selector & Profile Card */}
      <div className="bg-slate-900 border border-slate-800 rounded-xl p-6 shadow-xl">
        <div className="flex flex-wrap items-center justify-between gap-4 mb-6 pb-6 border-b border-slate-800">
          <div>
            <label className="block text-xs font-semibold text-slate-400 uppercase tracking-wider mb-2">
              Select Team Member (32)
            </label>
            <select
              value={selectedEmpId}
              onChange={(e) => setSelectedEmpId(Number(e.target.value))}
              className="bg-slate-800 text-white font-medium px-4 py-2 rounded-lg border border-slate-700 focus:outline-none focus:border-indigo-500 cursor-pointer min-w-[280px]"
            >
              {employees.map((e) => (
                <option key={e.id} value={e.id}>
                  {e.employee_code} - {e.full_name} ({e.pod_name.split(' ')[0]})
                </option>
              ))}
            </select>
          </div>

          {/* Quick Metrics */}
          <div className="flex items-center gap-4 text-center">
            <div className="bg-slate-800/80 px-4 py-2.5 rounded-lg border border-slate-700">
              <div className="text-xs text-slate-400">Working Days</div>
              <div className="text-lg font-bold text-indigo-400">{workCount}</div>
            </div>
            <div className="bg-slate-800/80 px-4 py-2.5 rounded-lg border border-slate-700">
              <div className="text-xs text-slate-400">Weekly Offs</div>
              <div className="text-lg font-bold text-slate-300">{offCount}</div>
            </div>
            <div className="bg-slate-800/80 px-4 py-2.5 rounded-lg border border-slate-700">
              <div className="text-xs text-slate-400">Approved Leaves</div>
              <div className="text-lg font-bold text-amber-400">{leaveCount}</div>
            </div>
          </div>
        </div>

        {/* Profile Details */}
        <div className="grid grid-cols-1 md:grid-cols-3 gap-6">
          <div className="flex items-start gap-3">
            <div className="w-12 h-12 rounded-xl bg-indigo-500/10 border border-indigo-500/20 flex items-center justify-center text-indigo-400 font-bold text-lg">
              {emp.full_name.charAt(0)}
            </div>
            <div>
              <div className="text-base font-bold text-white flex items-center gap-2">
                {emp.full_name}
                {emp.is_pod_lead && (
                  <span className="px-2 py-0.5 rounded text-[10px] bg-amber-500/20 text-amber-300 font-bold border border-amber-500/30 flex items-center gap-1">
                    <Star className="w-3 h-3 fill-amber-300" /> POD LEAD
                  </span>
                )}
              </div>
              <div className="text-xs text-slate-400 font-mono mt-0.5 flex items-center gap-1">
                <Mail className="w-3 h-3" /> {emp.email}
              </div>
              <div className="text-xs text-indigo-300 mt-1">
                Pod: <strong>{emp.pod_name}</strong>
              </div>
            </div>
          </div>

          {/* Assigned Brand/Processes */}
          <div className="md:col-span-2 bg-slate-950/60 p-4 rounded-xl border border-slate-800/80">
            <div className="text-xs font-semibold text-slate-400 uppercase tracking-wider mb-2 flex items-center gap-1.5">
              <Briefcase className="w-3.5 h-3.5 text-indigo-400" />
              Primary Resource Allocations
            </div>
            {emp.assigned_brands.length > 0 ? (
              <div className="flex flex-wrap gap-2">
                {emp.assigned_brands.map((b, idx) => (
                  <div
                    key={idx}
                    className="px-3 py-1.5 rounded-lg bg-slate-800/90 border border-slate-700 text-xs text-slate-200"
                  >
                    <strong>{b.brand_name}</strong>
                    <span className="text-slate-400 ml-1.5 text-[11px]">({b.process_name})</span>
                  </div>
                ))}
              </div>
            ) : (
              <div className="text-xs text-slate-400 italic">
                Cross-pod floating specialist and backup reserve.
              </div>
            )}
          </div>
        </div>
      </div>

      {/* Monthly Timesheet Calendar Grid */}
      <div className="bg-slate-900 border border-slate-800 rounded-xl p-6 shadow-xl">
        <h3 className="text-sm font-bold text-white mb-4 flex items-center gap-2">
          <Calendar className="w-4 h-4 text-indigo-400" />
          Monthly Shift & Attendance Schedule
        </h3>

        <div className="grid grid-cols-2 sm:grid-cols-4 md:grid-cols-7 gap-2.5">
          {dates.map((d) => {
            const dateObj = new Date(d);
            const dayName = dateObj.toLocaleDateString('en-US', { weekday: 'short' });
            const dayNum = dateObj.getDate();
            const st = emp.days[d];
            const isHoliday = holidayDateMap.has(d);

            let bgClass = 'bg-slate-800/40 border-slate-700/60 text-slate-300';
            let badge = 'STANDBY';

            if (st?.status === 'working') {
              bgClass = 'bg-indigo-500/15 border-indigo-500/40 text-indigo-200';
              badge = 'WORKING';
            } else if (st?.status === 'weekly_off') {
              bgClass = 'bg-slate-800/80 border-slate-700 text-slate-400';
              badge = 'WEEKLY OFF';
            } else if (st?.status === 'leave') {
              bgClass = 'bg-amber-500/20 border-amber-500/40 text-amber-200';
              badge = 'ON LEAVE';
            } else if (isHoliday) {
              bgClass = 'bg-purple-500/20 border-purple-500/40 text-purple-200';
              badge = 'HOLIDAY';
            }

            return (
              <div
                key={d}
                className={`p-3 rounded-xl border flex flex-col justify-between min-h-[90px] transition hover:border-slate-500 ${bgClass}`}
              >
                <div className="flex items-center justify-between">
                  <span className="text-[10px] font-bold uppercase tracking-wider opacity-75">
                    {dayName}
                  </span>
                  <span className="text-sm font-bold">{dayNum}</span>
                </div>

                <div className="my-1">
                  <div className="text-[10px] font-bold uppercase tracking-wider">{badge}</div>
                  {st?.status === 'working' && (
                    <div className="text-xs font-semibold text-white truncate mt-0.5">
                      {st.label}
                    </div>
                  )}
                  {st?.status === 'leave' && (
                    <div className="text-[10px] text-amber-300/80 truncate mt-0.5">
                      {st.label.replace('Approved Leave (', '').replace(')', '')}
                    </div>
                  )}
                  {isHoliday && (
                    <div className="text-[10px] text-purple-300/80 truncate mt-0.5">
                      {holidayDateMap.get(d)}
                    </div>
                  )}
                </div>
              </div>
            );
          })}
        </div>
      </div>
    </div>
  );
};
