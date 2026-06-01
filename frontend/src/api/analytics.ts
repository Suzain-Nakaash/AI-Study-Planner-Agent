import api from './axios';
import { DashboardStats, Analytics } from '../types';

export interface ProgressUpdatePayload {
  plan_id: number;
  subject: string;
  topic: string;
  completed: boolean;
  score?: number;
  time_spent_minutes?: number;
  notes?: string;
  difficulty_rating?: number;
}

export const analyticsAPI = {
  getProgress: async (planId: number) => {
    const response = await api.get(`/api/progress/${planId}`);
    return response.data;
  },
  getStreak: async (planId: number) => {
    const response = await api.get(`/api/progress/${planId}/streak`);
    return response.data;
  },
  updateProgress: async (data: ProgressUpdatePayload) => {
    const response = await api.post('/api/progress/update', data);
    return response.data;
  },
  getGraphVisualization: async () => {
    const response = await api.get('/api/graph/visualize');
    return response.data;
  },
};
