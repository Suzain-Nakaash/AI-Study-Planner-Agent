import api from './axios';

// Matches the backend's StudyPlanRequest schema
export interface GeneratePlanPayload {
  exam_name: string;
  subjects: string[];
  hours_per_day: number;
  study_intensity: 'low' | 'medium' | 'high';
}

// Matches the backend's StudyPlanResponse schema
export interface StudyPlanBackend {
  id: number;
  exam_name: string;
  subjects: string[];
  hours_per_day: number;
  study_intensity: string;
  syllabus: Record<string, string[]> | null;
  schedule: Record<string, unknown>[] | null;
  total_topics: number;
  completed_count: number;
  progress_percentage: number;
  status: string;
  created_at: string;
  updated_at: string | null;
}

export interface StudyPlanListBackend {
  plans: StudyPlanBackend[];
  total_count: number;
}

// Normalize plan data to handle legacy DB records where
// subjects might be a space-separated string instead of JSON array
function normalizePlan(plan: any): StudyPlanBackend {
  return {
    ...plan,
    subjects: Array.isArray(plan.subjects)
      ? plan.subjects
      : typeof plan.subjects === 'string'
        ? plan.subjects.split(' ').filter(Boolean)
        : [],
    syllabus: typeof plan.syllabus === 'string' ? null : plan.syllabus,
    schedule: typeof plan.schedule === 'string' ? null : plan.schedule,
  };
}

export const studyPlansAPI = {
  getAll: async (): Promise<StudyPlanListBackend> => {
    const response = await api.get('/api/plans');
    const data = response.data;
    return {
      plans: (data.plans || []).map(normalizePlan),
      total_count: data.total_count,
    };
  },
  getById: async (id: number | string): Promise<StudyPlanBackend> => {
    const response = await api.get(`/api/plans/${id}`);
    return normalizePlan(response.data);
  },
  generate: async (data: GeneratePlanPayload): Promise<StudyPlanBackend> => {
    const response = await api.post('/api/plans/generate', data);
    return response.data;
  },
  regenerate: async (id: number | string): Promise<StudyPlanBackend> => {
    const response = await api.put(`/api/plans/${id}/regenerate`);
    return response.data;
  },
  delete: async (id: number | string) => {
    const response = await api.delete(`/api/plans/${id}`);
    return response.data;
  },
};
