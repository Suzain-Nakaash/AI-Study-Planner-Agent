import api from './axios';

export interface InsightResponse {
  plan_id: number;
  insight_type: string;
  content: string;
  weak_subjects: string[];
  recommendations: string[];
  study_tips: string[];
  progress_snapshot: number | null;
  generated_at: string | null;
}

export const aiAPI = {
  generateInsights: async (planId: number): Promise<InsightResponse> => {
    const response = await api.post(`/api/insights/${planId}/generate`);
    return response.data;
  },
  getInsights: async (planId: number) => {
    const response = await api.get(`/api/insights/${planId}`);
    return response.data;
  },
};
