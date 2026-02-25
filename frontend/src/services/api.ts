import axios from 'axios';

const API_BASE_URL = process.env.NEXT_PUBLIC_API_URL || 'http://127.0.0.1:8000';

const api = axios.create({
  baseURL: API_BASE_URL,
  headers: {
    'Content-Type': 'application/json',
  },
});

// Health check
export const healthCheck = async () => {
  const response = await api.get('/api/health/');
  return response.data;
};

// Inventory endpoints
export const getInventory = async () => {
  const response = await api.get('/api/inventory/');
  return response.data;
};

export const updateInventory = async (id: string, data: any) => {
  const response = await api.put(`/api/inventory/${id}/`, data);
  return response.data;
};

// Orders endpoints
export const getOrders = async () => {
  const response = await api.get('/api/orders/');
  return response.data;
};

export const createOrder = async (data: any) => {
  const response = await api.post('/api/orders/', data);
  return response.data;
};

// Analytics endpoints
export const getAnalytics = async () => {
  const response = await api.get('/api/analytics/');
  return response.data;
};

// Dashboard endpoints
export const getDashboardData = async () => {
  const response = await api.get('/api/dashboard/');
  return response.data;
};

// Forecast endpoints
export const getForecasts = async () => {
  const response = await api.get('/api/forecasts/');
  return response.data;
};

// Risk assessment endpoints
export const getRiskAssessment = async () => {
  const response = await api.get('/api/risk-assessment/');
  return response.data;
};

export default api;
