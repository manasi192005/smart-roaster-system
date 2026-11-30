import React, { useState } from 'react';
import { Building2, CheckCircle2, AlertOctagon, CalendarOff, ShieldAlert } from 'lucide-react';
import { BrandSchedule } from '../types';

interface BrandViewProps {
  dates: string[];
  brands: BrandSchedule[];
}

export const BrandView: React.FC<BrandViewProps> = ({ dates, brands }) => {
  const [filterType, setFilterType] = useState<'all' | 'single' | 'multi'>('all');

  // Multi-resource brands are Apex Footwear and Lumin Skin Clinic
  const isMulti = (b: BrandSchedule) =>
    b.name.includes('Apex') || b.name.includes('Lumin');

  const filteredBrands = brands.filter((b) => {
    if (filterType === 'single') return !isMulti(b);
    if (filterType === 'multi') return isMulti(b);
    return true;
  });

  return (
    <div className="space-y-4">
      {/* Filters and Explanatory Stats */}
      <div className="flex flex-wrap items-center justify-between gap-4 bg-slate-900/60 p-3 rounded-xl border border-slate-800">
        <div className="flex items-center gap-2">
          <span className="text-xs text-slate-400 font-medium">Filter Brands:</span>
          {(['all', 'single', 'multi'] as const).map((type) => (
            <button
              key={type}
              onClick={() => setFilterType(type)}
              className={`px-3 py-1 rounded-lg text-xs font-semibold uppercase tracking-wider transition cursor-pointer ${
                filterType === type
                  ? 'bg-indigo-600 text-white shadow-md shadow-indigo-600/20'
                  : 'bg-slate-800 text-slate-400 hover:text-slate-200'
              }`}
            >
              {type === 'all'
                ? 'All 12 Brands'
                : type === 'single'
                ? '80% Single-Resource Dedicated (10)'
                : '20% Multi-Resource (2)'}
            </button>
          ))}
        </div>

        <div className="flex items-center gap-4 text-xs">
          <div className="flex items-center gap-1.5 text-emerald-400">
            <CheckCircle2 className="w-3.5 h-3.5" />
            <span>Coverage Met</span>
          </div>
          <div className="flex items-center gap-1.5 text-rose-400">
            <AlertOctagon className="w-3.5 h-3.5" />
            <span>Coverage Gap</span>
          </div>
          <div className="flex items-center gap-1.5 text-slate-400">
            <CalendarOff className="w-3.5 h-3.5" />
            <span>Closed / Holiday</span>
          </div>
        </div>
      </div>

      {/* Brand Grid Table */}
      <div className="bg-slate-900 border border-slate-800 rounded-xl overflow-hidden shadow-xl">
        <div className="overflow-x-auto max-h-[70vh]">
          <table className="w-full text-left border-collapse text-xs">
            <thead className="bg-slate-950 sticky top-0 z-20 shadow-md">
              <tr className="border-b border-slate-800">
                <th className="p-3 font-semibold text-slate-300 sticky left-0 bg-slate-950 z-30 min-w-[240px] border-r border-slate-800">
                  Brand & Operating Policy ({filteredBrands.length})
                </th>
                {dates.map((d) => {
                  const dayObj = new Date(d);
                  return (
                    <th key={d} className="p-2 text-center min-w-[55px] border-r border-slate-800/60 text-slate-300">
                      <div className="text-[10px] uppercase font-bold">{dayObj.toLocaleDateString('en-US', { weekday: 'short' })}</div>
                      <div className="text-xs">{dayObj.getDate()}</div>
                    </th>
                  );
                })}
              </tr>
            </thead>
            <tbody className="divide-y divide-slate-800/60">
              {filteredBrands.map((brand) => {
                const multi = isMulti(brand);
                const is365 = brand.name.includes('Apex') || brand.name.includes('Lumin');

                return (
                  <tr key={brand.id} className="hover:bg-slate-800/40 transition">
                    <td className="p-3 sticky left-0 bg-slate-900/95 z-10 border-r border-slate-800 backdrop-blur-sm">
                      <div className="font-semibold text-slate-100 flex items-center justify-between">
                        <span>{brand.name}</span>
                        <span
                          className={`px-1.5 py-0.5 rounded text-[9px] font-bold ${
                            multi
                              ? 'bg-violet-500/20 text-violet-300 border border-violet-500/30'
                              : 'bg-indigo-500/20 text-indigo-300 border border-indigo-500/30'
                          }`}
                        >
                          {multi ? 'MULTI-RESOURCE' : 'DEDICATED 1:1'}
                        </span>
                      </div>
                      <div className="text-[10px] text-slate-400 mt-0.5 flex items-center gap-2">
                        {is365 ? (
                          <span className="text-amber-400 font-semibold">365-Day Operations</span>
                        ) : brand.name.includes('PureRoot') ? (
                          <span>5-Day (Mon-Fri)</span>
                        ) : (
                          <span>6-Day (Mon-Sat)</span>
                        )}
                      </div>
                    </td>

                    {dates.map((d) => {
                      const dayStatus = brand.days[d];
                      if (!dayStatus) return <td key={d} className="p-1 border-r border-slate-800/40 text-center">-</td>;

                      if (!dayStatus.is_working) {
                        return (
                          <td key={d} className="p-1 border-r border-slate-800/40 text-center">
                            <div
                              title="Operating Calendar: Closed / Holiday"
                              className="w-full h-7 flex items-center justify-center rounded bg-slate-800/50 text-slate-500 text-[10px]"
                            >
                              -
                            </div>
                          </td>
                        );
                      }

                      if (dayStatus.status === 'gap') {
                        return (
                          <td key={d} className="p-1 border-r border-slate-800/40 text-center">
                            <div
                              title={`Coverage Gap! Needed: ${dayStatus.min_staff}, Assigned: ${dayStatus.assigned_count}`}
                              className="w-full h-7 flex items-center justify-center rounded bg-rose-500/20 text-rose-300 border border-rose-500/40 text-[10px] font-bold animate-pulse cursor-pointer"
                            >
                              0/{dayStatus.min_staff}
                            </div>
                          </td>
                        );
                      }

                      return (
                        <td key={d} className="p-1 border-r border-slate-800/40 text-center">
                          <div
                            title={`Coverage Met: ${dayStatus.assigned_names.join(', ')}`}
                            className="w-full h-7 flex items-center justify-center rounded bg-emerald-500/20 text-emerald-300 border border-emerald-500/30 text-[10px] font-semibold cursor-pointer truncate px-1"
                          >
                            ✓ {dayStatus.assigned_count}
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
