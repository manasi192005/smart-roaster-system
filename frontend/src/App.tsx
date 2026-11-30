import React, { useState, useEffect } from 'react';
import { api } from './services/api';
import { MonthlyMatrixResponse, ConflictItem, CoverageStats } from './types';
import { Navbar } from './components/Navbar';
import { CompanyView } from './components/CompanyView';
import { PodView } from './components/PodView';
import { BrandView } from './components/BrandView';
import { ProcessView } from './components/ProcessView';
import { EmployeeView } from './components/EmployeeView';
import { ConflictModal } from './components/ConflictModal';
import { ChangeSimulatorModal } from './components/ChangeSimulatorModal';
import { Sparkles, AlertCircle, RefreshCw } from 'lucide-react';

export function App() {
  const [year, setYear] = useState<number>(2026);
  const [month, setMonth] = useState<number>(11);
  const [activeTab, setActiveTab] = useState<string>('company');
  const [data, setData] = useState<MonthlyMatrixResponse | null>(null);
  const [isLoading, setIsLoading] = useState<boolean>(true);
  const [isGenerating, setIsGenerating] = useState<boolean>(false);
  const [conflicts, setConflicts] = useState<ConflictItem[]>([]);
  const [warnings, setWarnings] = useState<string[]>([]);
  const [stats, setStats] = useState<CoverageStats | null>(null);

  const [isSimulatorOpen, setIsSimulatorOpen] = useState<boolean>(false);
  const [isConflictOpen, setIsConflictOpen] = useState<boolean>(false);

  // Load monthly matrix data
  const loadData = async (y = year, m = month) => {
    setIsLoading(true);
    try {
      const res = await api.getMonthlyMatrix(y, m);
      setData(res);
    } catch (err: any) {
      console.error('Failed to load matrix:', err);
    } finally {
      setIsLoading(false);
    }
  };

  useEffect(() => {
    loadData(year, month);
  }, [year, month]);

  // Handle Roster Generation
  const handleGenerate = async () => {
    if (!data) return;
    setIsGenerating(true);
    const startDate = `${year}-${String(month).padStart(2, '0')}-01`;
    const lastDay = new Date(year, month, 0).getDate();
    const endDate = `${year}-${String(month).padStart(2, '0')}-${String(lastDay).padStart(2, '0')}`;

    try {
      const res = await api.generateRoster(startDate, endDate);
      setConflicts(res.conflicts || []);
      setWarnings(res.warnings || []);
      setStats(res.stats || null);

      // Refresh matrix with new assignments
      await loadData(year, month);

      if (res.conflicts && res.conflicts.length > 0) {
        setIsConflictOpen(true);
      }
    } catch (err: any) {
      alert(`Generation failed: ${err.response?.data?.detail || err.message}`);
    } finally {
      setIsGenerating(false);
    }
  };

  // Handle DB reset / seed
  const handleResetSeed = async () => {
    if (!confirm('Re-seed the database with 32 employees, 5 pods, and 12 brands?')) return;
    setIsLoading(true);
    try {
      await api.seedDatabase();
      await loadData(year, month);
      alert('Database seeded successfully!');
    } catch (err: any) {
      alert('Failed to seed database: ' + err.message);
    } finally {
      setIsLoading(false);
    }
  };

  return (
    <div className="min-h-screen bg-slate-950 text-slate-100 flex flex-col font-sans">
      <Navbar
        year={year}
        month={month}
        onYearChange={setYear}
        onMonthChange={setMonth}
        onGenerate={handleGenerate}
        onResetSeed={handleResetSeed}
        onOpenSimulator={() => setIsSimulatorOpen(true)}
        onOpenConflicts={() => setIsConflictOpen(true)}
        isGenerating={isGenerating}
        stats={stats}
        conflicts={conflicts}
        activeTab={activeTab}
        setActiveTab={setActiveTab}
      />

      <main className="max-w-7xl mx-auto px-4 sm:px-6 py-6 flex-1 w-full">
        {isLoading && !data ? (
          <div className="flex flex-col items-center justify-center py-24 text-slate-400">
            <RefreshCw className="w-8 h-8 animate-spin text-indigo-500 mb-3" />
            <p className="text-sm font-medium">Loading roster matrix and team data...</p>
          </div>
        ) : !data ? (
          <div className="bg-slate-900 border border-slate-800 rounded-2xl p-12 text-center max-w-md mx-auto my-12">
            <AlertCircle className="w-12 h-12 text-amber-400 mx-auto mb-3" />
            <h3 className="text-base font-bold text-white mb-2">No Roster Data Available</h3>
            <p className="text-xs text-slate-400 mb-5">
              Click below to seed the database with the benchmark 32-employee operations dataset.
            </p>
            <button
              onClick={handleResetSeed}
              className="px-4 py-2 bg-indigo-600 hover:bg-indigo-700 text-white rounded-lg text-sm font-medium shadow-lg transition"
            >
              Seed Sample Dataset
            </button>
          </div>
        ) : (
          <div className="space-y-6">
            {activeTab === 'company' && (
              <CompanyView
                dates={data.dates}
                employees={data.employees}
                holidays={data.holidays}
                pods={data.pods}
              />
            )}

            {activeTab === 'pod' && (
              <PodView
                dates={data.dates}
                employees={data.employees}
                pods={data.pods}
              />
            )}

            {activeTab === 'brand' && (
              <BrandView
                dates={data.dates}
                brands={data.brands}
              />
            )}

            {activeTab === 'process' && (
              <ProcessView
                dates={data.dates}
                employees={data.employees}
                processes={data.processes}
              />
            )}

            {activeTab === 'employee' && (
              <EmployeeView
                dates={data.dates}
                employees={data.employees}
                holidays={data.holidays}
              />
            )}
          </div>
        )}
      </main>

      {/* Modals */}
      <ConflictModal
        isOpen={isConflictOpen}
        onClose={() => setIsConflictOpen(false)}
        conflicts={conflicts}
        warnings={warnings}
      />

      {data && (
        <ChangeSimulatorModal
          isOpen={isSimulatorOpen}
          onClose={() => setIsSimulatorOpen(false)}
          employees={data.employees}
          dates={data.dates}
        />
      )}
    </div>
  );
}

export default App;
