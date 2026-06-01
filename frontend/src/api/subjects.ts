import api from './axios';
import { Subject } from '../types';

export const subjectsAPI = {
  getAll: async (): Promise<Subject[]> => {
    const response = await api.get('/api/subjects');
    return response.data;
  },
  create: async (data: any): Promise<Subject> => {
    const response = await api.post('/api/subjects', data);
    return response.data;
  },
  update: async (id: string, data: Partial<Subject>): Promise<Subject> => {
    const response = await api.put(`/api/subjects/${id}`, data);
    return response.data;
  },
  delete: async (id: string) => {
    const response = await api.delete(`/api/subjects/${id}`);
    return response.data;
  },
};
