import axios from 'axios';
import { useAuthStore } from '../store/useAuthStore';

const api = axios.create({
  // In development, Vite proxy handles forwarding /api to localhost:8000
  // In production, set VITE_API_URL to your backend URL
  baseURL: import.meta.env.VITE_API_URL || '',
  headers: {
    'Content-Type': 'application/json',
  },
});

// Interceptor to add JWT auth token to requests
api.interceptors.request.use(
  (config) => {
    const token = localStorage.getItem('token');
    if (token) {
      config.headers.Authorization = `Bearer ${token}`;
    }
    return config;
  },
  (error) => {
    return Promise.reject(error);
  }
);

api.interceptors.response.use(
  (response) => {
    return response;
  },
  (error) => {
    if (error.response?.status === 401) {
      // Handle unauthorized — clear token and redirect
      localStorage.removeItem('token');
      useAuthStore.getState().logout();
    }
    return Promise.reject(error);
  }
);

export default api;
