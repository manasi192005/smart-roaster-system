import React from 'react';
import {
  Calendar,
  Sparkles,
  AlertTriangle,
  RefreshCw,
  Users,
  Building2,
  Layers,
  CheckCircle2,
  SlidersHorizontal
} from 'lucide-react';
import { CoverageStats, ConflictItem } from '../types';

interface NavbarProps {
  year: number;
  month: number;
  onYearChange: (y: number) => void;
  onMonthChange: (m: number) => void;
  onGenerate: () => void;
  onResetSeed: () => void;
  onOpenSimulator: () => void;
  onOpenConflicts: () => void;
  isGenerating: boolean;
  stats: CoverageStats | null;
  conflicts: ConflictItem[];
  activeTab: string;
  setActiveTab: (tab: string) => void;
}

const MONTHS = [
  'January', 'February', 'March', 'April', 'May', 'June',
  'July', 'August', 'September', 'October', 'November', 'December'
];

export const Navbar: React.FC<NavbarProps> = ({
  year,
  month,
  onYearChange,
  onMonthChange,
  onGenerate,
  onResetSeed,
  onOpenSimulator,
  onOpenConflicts,
  isGenerating,
  stats,
  conflicts,
  activeTab,
  setActiveTab
}) => {
  return (
    <header className="border-b border-slate-800 bg-slate-900/95 sticky top-0 z-40 backdrop-blur">
      {/* Top Bar */}
      <div className="max-w-7xl mx-auto px-4 sm:px-6 py-3 flex flex-wrap items-center justify-between gap-4">
        <div className="flex items-center gap-3">
          <div className="w-10 h-10 rounded-xl bg-gradient-to-tr from-indigo-600 to-violet-500 flex items-center justify-center shadow-lg shadow-indigo-500/20">
            <Calendar className="w-5 h-5 text-white" />
          </div>
          <div>
            <h1 className="text-lg font-bold text-white tracking-tight flex items-center gap-2">
              Smart Roster Management
              <span className="text-xs px-2 py-0.5 rounded-full bg-indigo-500/10 text-indigo-400 border border-indigo-500/20 font-medium">
                D2C Ops
              </span>
            </h1>
            <p className="text-xs text-slate-400">
              Multi-brand, 365-day scheduling & conflict resolution
            </p>
          </div>
        </div>

        {/* Action Controls */}
        <div className="flex items-center flex-wrap gap-2.5">
          {/* Month & Year Selectors */}
          <div className="flex items-center bg-slate-800/80 border border-slate-700 rounded-lg p-1 text-sm">
            <select
              value={month}
              onChange={(e) => onMonthChange(Number(e.target.value))}
              aria-label="Select planning month"
              className="bg-transparent text-slate-200 px-2 py-1 focus:outline-none cursor-pointer"
            >
              {MONTHS.map((m, idx) => (
                <option key={m} value={idx + 1} className="bg-slate-800 text-white">
                  {m}
                </option>
              ))}
            </select>
            <select
              value={year}
              onChange={(e) => onYearChange(Number(e.target.value))}
              aria-label="Select planning year"
              className="bg-transparent text-slate-200 px-2 py-1 border-l border-slate-700 focus:outline-none cursor-pointer"
            >
              <option value={2026} className="bg-slate-800 text-white">2026</option>
              <option value={2027} className="bg-slate-800 text-white">2027</option>
            </select>
          </div>

          {/* Generate Roster Button */}
          <button
            onClick={onGenerate}
            disabled={isGenerating}
            className="flex items-center gap-2 px-3.5 py-1.5 rounded-lg bg-gradient-to-r from-indigo-500 to-indigo-600 hover:from-indigo-600 hover:to-indigo-700 text-white text-sm font-medium shadow-md shadow-indigo-600/20 transition-all disabled:opacity-50 cursor-pointer"
          >
            <Sparkles className={`w-4 h-4 ${isGenerating ? 'animate-spin' : ''}`} />
            {isGenerating ? 'Generating...' : 'Generate Roster'}
          </button>

          {/* What-If Simulator (Requirement F) */}
          <button
            onClick={onOpenSimulator}
            className="flex items-center gap-2 px-3 py-1.5 rounded-lg bg-violet-500/10 hover:bg-violet-500/20 text-violet-300 border border-violet-500/30 text-sm font-medium transition-all cursor-pointer"
          >
            <SlidersHorizontal className="w-4 h-4" />
            What-If Simulator
          </button>

          {/* Conflicts Alert Button */}
          <button
            onClick={onOpenConflicts}
            className={`flex items-center gap-1.5 px-3 py-1.5 rounded-lg text-sm font-medium border transition-all cursor-pointer ${
              conflicts.length > 0
                ? 'bg-rose-500/10 text-rose-300 border-rose-500/30 hover:bg-rose-500/20'
                : 'bg-emerald-500/10 text-emerald-300 border-emerald-500/30 hover:bg-emerald-500/20'
            }`}
          >
            <AlertTriangle className="w-4 h-4" />
            Conflicts
            {conflicts.length > 0 && (
              <span className="ml-1 px-1.5 py-0.2 bg-rose-500 text-white text-xs rounded-full font-bold">
                {conflicts.length}
              </span>
            )}
          </button>

          {/* Reset Seed Button */}
          <button
            onClick={onResetSeed}
            title="Reset to initial 32-employee benchmark dataset"
            className="p-2 rounded-lg bg-slate-800 hover:bg-slate-700 text-slate-300 border border-slate-700 transition cursor-pointer"
          >
            <RefreshCw className="w-4 h-4" />
          </button>
        </div>
      </div>

      {/* KPI Stats Strip */}
      <div className="bg-slate-950/60 border-t border-slate-800/80 px-4 sm:px-6 py-2.5">
        <div className="max-w-7xl mx-auto flex flex-wrap items-center justify-between gap-4 text-xs">
          <div className="flex items-center gap-6">
            <div className="flex items-center gap-2 text-slate-300">
              <Users className="w-3.5 h-3.5 text-indigo-400" />
              <span><strong>32</strong> Active Employees</span>
            </div>
            <div className="flex items-center gap-2 text-slate-300">
              <Layers className="w-3.5 h-3.5 text-violet-400" />
              <span><strong>5</strong> Operational Pods</span>
            </div>
            <div className="flex items-center gap-2 text-slate-300">
              <Building2 className="w-3.5 h-3.5 text-amber-400" />
              <span><strong>12</strong> D2C Brands (83% Dedicated 1-to-1)</span>
            </div>
          </div>

          <div className="flex items-center gap-4">
            {stats && (
              <div className="flex items-center gap-2">
                <span className="text-slate-400">Coverage Fulfillment:</span>
                <span className="font-semibold text-emerald-400">
                  {stats.coverage_percentage}% ({stats.total_slots_filled}/{stats.total_slots_needed} slots)
                </span>
              </div>
            )}
            <div className="flex items-center gap-1.5">
              <span className="w-2 h-2 rounded-full bg-emerald-500 animate-pulse"></span>
              <span className="text-slate-400">Scheduling Engine Online</span>
            </div>
          </div>
        </div>
      </div>

      {/* 5 View Tabs */}
      <div className="max-w-7xl mx-auto px-4 sm:px-6 flex gap-2 pt-2 border-t border-slate-800 overflow-x-auto">
        {[
          { id: 'company', label: '1. Company-Wide View' },
          { id: 'pod', label: '2. Pod-Wise View' },
          { id: 'brand', label: '3. Brand-Wise View' },
          { id: 'process', label: '4. Process-Wise View' },
          { id: 'employee', label: '5. Individual Employee View' }
        ].map((tab) => (
          <button
            key={tab.id}
            onClick={() => setActiveTab(tab.id)}
            className={`px-4 py-2.5 text-sm font-medium border-b-2 transition whitespace-nowrap cursor-pointer ${
              activeTab === tab.id
                ? 'border-indigo-500 text-indigo-300 bg-indigo-500/5'
                : 'border-transparent text-slate-400 hover:text-slate-200 hover:border-slate-700'
            }`}
          >
            {tab.label}
          </button>
        ))}
      </div>
    </header>
  );
};
