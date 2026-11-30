import axios from 'axios';
import {
  MonthlyMatrixResponse,
  RosterGenerateResponse,
  SimulateChangeResponse
} from '../types';

const API_BASE_URL = import.meta.env.VITE_API_BASE_URL || 'http://127.0.0.1:8000';

const client = axios.create({
  baseURL: API_BASE_URL,
  headers: {
    'Content-Type': 'application/json',
  },
});

export const api = {
  getMonthlyMatrix: async (year: number, month: number): Promise<MonthlyMatrixResponse> => {
    const res = await client.get<MonthlyMatrixResponse>('/roster/monthly', {
      params: { year, month }
    });
    return res.data;
  },

  generateRoster: async (startDate: string, endDate: string): Promise<RosterGenerateResponse> => {
    const res = await client.post<RosterGenerateResponse>('/roster/generate', {
      start_date: startDate,
      end_date: endDate
    });
    return res.data;
  },

  simulateChange: async (
    employeeId: number,
    date: string,
    changeType: string = 'leave',
    reason: string = 'Personal emergency'
  ): Promise<SimulateChangeResponse> => {
    const res = await client.post<SimulateChangeResponse>('/roster/simulate-change', {
      employee_id: employeeId,
      date,
      change_type: changeType,
      reason
    });
    return res.data;
  },

  seedDatabase: async (): Promise<{ message: string }> => {
    const res = await client.post<{ message: string }>('/seed');
    return res.data;
  },

  clearRoster: async (startDate: string, endDate: string): Promise<{ message: string }> => {
    const res = await client.delete<{ message: string }>('/roster/clear', {
      params: { start_date: startDate, end_date: endDate }
    });
    return res.data;
  }
};
