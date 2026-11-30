export interface EmployeeDayStatus {
  status: 'working' | 'weekly_off' | 'leave' | 'holiday' | 'unavailable' | 'standby';
  label: string;
  process?: string;
  brand_id?: number;
  process_id?: number;
}

export interface EmployeeSchedule {
  id: number;
  employee_code: string;
  full_name: string;
  email: string;
  pod_id: number;
  pod_name: string;
  is_pod_lead: boolean;
  assigned_brands: Array<{
    brand_id: number;
    brand_name: string;
    process_id: number;
    process_name: string;
  }>;
  days: Record<string, EmployeeDayStatus>;
}

export interface BrandDayStatus {
  is_working: boolean;
  min_staff: number;
  assigned_count: number;
  assigned_names: string[];
  status: 'met' | 'gap' | 'off';
}

export interface BrandSchedule {
  id: number;
  name: string;
  description: string;
  days: Record<string, BrandDayStatus>;
}

export interface PodInfo {
  id: number;
  name: string;
  lead_id: number | null;
}

export interface ProcessInfo {
  id: number;
  name: string;
}

export interface HolidayInfo {
  name: string;
  date: string;
}

export interface MonthlyMatrixResponse {
  year: number;
  month: number;
  month_name: string;
  dates: string[];
  employees: EmployeeSchedule[];
  brands: BrandSchedule[];
  pods: PodInfo[];
  processes: ProcessInfo[];
  holidays: HolidayInfo[];
}

export interface ConflictItem {
  type: string;
  severity: string;
  brand_id: number;
  brand_name: string;
  process_id: number;
  process_name: string;
  date: string;
  required_staff: number;
  assigned_staff: number;
  shortfall: number;
  message: string;
  suggested_action: string;
}

export interface CoverageStats {
  total_slots_needed: number;
  total_slots_filled: number;
  coverage_percentage: number;
  gap_count: number;
}

export interface RosterGenerateResponse {
  assignments: Array<{
    id: number;
    employee_id: number;
    brand_id: number;
    process_id: number;
    start_date: string;
    end_date: string;
    is_primary: boolean;
  }>;
  warnings: string[];
  conflicts: ConflictItem[];
  stats: CoverageStats;
}

export interface SimulateChangeResponse {
  employee_id: number;
  employee_name: string;
  date: string;
  change_type: string;
  severity: 'CRITICAL' | 'MEDIUM' | 'LOW';
  affected_brand: string | null;
  affected_process: string | null;
  is_single_resource_brand: boolean;
  analysis: string;
  remaining_brand_staff_count: number;
  available_pod_backups: Array<{
    id: number;
    employee_code: string;
    full_name: string;
    email: string;
    status: string;
  }>;
  recommended_action: string;
}
