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
  const response = await api.get('/api/inventory/inventory/');
  return response.data;
};

export const updateInventory = async (id: string, data: any) => {
  const response = await api.put(`/api/inventory/inventory/${id}/`, data);
  return response.data;
};

// Orders endpoints
export const getOrders = async () => {
  const [purchaseOrders, salesOrders] = await Promise.all([
    api.get('/api/orders/purchase-orders/'),
    api.get('/api/orders/sales-orders/'),
  ]);
  return [...purchaseOrders.data, ...salesOrders.data];
};

export const createOrder = async (data: any) => {
  const target = data?.type === 'sales' ? '/api/orders/sales-orders/' : '/api/orders/purchase-orders/';
  const response = await api.post(target, data);
  return response.data;
};

// Analytics endpoints
export const getAnalytics = async () => {
  const response = await api.get('/api/risk-analytics/analytics/dashboard/');
  return response.data;
};

// Dashboard endpoints
export const getDashboardData = async () => {
  const response = await api.get('/api/core/dashboard/');
  return response.data;
};

// Forecast endpoints
export const getForecasts = async () => {
  const response = await api.get('/api/ai/forecasts/');
  return response.data;
};

// Risk assessment endpoints
export const getRiskAssessment = async () => {
  const response = await api.get('/api/ai/risks/');
  return response.data;
};

// AI Copilot session management
export const getCopilotSessions = async () => {
  const response = await api.get('/api/ai/copilot/sessions/');
  return response.data;
};

export const exportCopilotChat = async (sessionId: string) => {
  const response = await api.post('/api/ai/copilot/export/', { session_id: sessionId });
  return response.data;
};

export const getCopilotHealth = async () => {
  const response = await api.get('/api/ai/copilot/health/');
  return response.data;
};

// Inventory statistics
export const getInventoryStats = async () => {
  const response = await api.get('/api/inventory/stats/');
  return response.data;
};

// Orders analytics
export const getOrdersAnalytics = async () => {
  const response = await api.get('/api/orders/analytics/');
  return response.data;
};

// Anomaly detection
export const getAnomalies = async () => {
  const response = await api.get('/api/ai/anomalies/');
  return response.data;
};

export default api;
