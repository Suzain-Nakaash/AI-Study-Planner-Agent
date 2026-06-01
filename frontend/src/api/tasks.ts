import api from './axios';
import { Task } from '../types';

export const tasksAPI = {
  getAll: async (): Promise<Task[]> => {
    const response = await api.get('/api/tasks');
    return response.data;
  },
  create: async (data: any): Promise<Task> => {
    const response = await api.post('/api/tasks', data);
    return response.data;
  },
  update: async (id: string, data: Partial<Task>): Promise<Task> => {
    const response = await api.put(`/api/tasks/${id}`, data);
    return response.data;
  },
  delete: async (id: string) => {
    const response = await api.delete(`/api/tasks/${id}`);
    return response.data;
  },
};
