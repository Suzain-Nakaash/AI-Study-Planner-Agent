import api from './axios';
import { User } from '../types';

export const authAPI = {
  register: async (data: { username: string; email: string; password: string }) => {
    const response = await api.post('/api/auth/register', data);
    return response.data;
  },
  login: async (data: { username: string; password: string }) => {
    const response = await api.post('/api/auth/login', data);
    return response.data;
  },
  logout: async () => {
    // Backend doesn't have a logout endpoint — just clear local token
    localStorage.removeItem('token');
    return { message: 'Logged out' };
  },
  me: async (): Promise<User> => {
    const response = await api.get('/api/auth/me');
    return response.data;
  },
};
