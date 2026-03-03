import api from './api';

export const dashboardService = {
  getDashboardData: async (): Promise<any> => {
    const response = await api.get('/core/dashboard/');
    return response.data;
  },

  getHealthCheck: async (): Promise<any> => {
    const response = await api.get('/health/');
    return response.data;
  },

  getApiInfo: async (): Promise<any> => {
    const response = await api.get('/core/info/');
    return response.data;
  },

  getForecasts: async (): Promise<any> => {
    const response = await api.get('/ai/forecasts/');
    return response.data;
  },

  getRisks: async (): Promise<any> => {
    const response = await api.get('/ai/risks/');
    return response.data;
  },

  getCopilotResponse: async (query: string, sessionId?: string): Promise<any> => {
    const response = await api.post('/ai/copilot/chat/', { query, session_id: sessionId });
    return response.data;
  },

  getCopilotSessions: async (): Promise<any> => {
    const response = await api.get('/ai/copilot/sessions/');
    return response.data;
  },

  exportCopilotChat: async (sessionId: string): Promise<any> => {
    const response = await api.post('/ai/copilot/export/', { session_id: sessionId });
    return response.data;
  },

  getCopilotHealth: async (): Promise<any> => {
    const response = await api.get('/ai/copilot/health/');
    return response.data;
  },

  getAnomalies: async (): Promise<any> => {
    const response = await api.get('/ai/anomalies/');
    return response.data;
  },
};

export const orderService = {
  // Purchase Orders
  getPurchaseOrders: async (): Promise<any[]> => {
    const response = await api.get('/orders/purchase-orders/');
    return response.data;
  },

  createPurchaseOrder: async (order: any): Promise<any> => {
    const response = await api.post('/orders/purchase-orders/', order);
    return response.data;
  },

  updatePurchaseOrder: async (id: string, order: any): Promise<any> => {
    const response = await api.put(`/orders/purchase-orders/${id}/`, order);
    return response.data;
  },

  getPurchaseOrder: async (id: string): Promise<any> => {
    const response = await api.get(`/orders/purchase-orders/${id}/`);
    return response.data;
  },

  deletePurchaseOrder: async (id: string): Promise<void> => {
    await api.delete(`/orders/purchase-orders/${id}/`);
  },

  approvePurchaseOrder: async (id: string): Promise<any> => {
    const response = await api.post(`/orders/purchase-orders/${id}/approve/`);
    return response.data;
  },

  cancelPurchaseOrder: async (id: string): Promise<any> => {
    const response = await api.post(`/orders/purchase-orders/${id}/cancel/`);
    return response.data;
  },

  markPurchaseOrderDelivered: async (id: string): Promise<any> => {
    const response = await api.post(`/orders/purchase-orders/${id}/mark_delivered/`);
    return response.data;
  },

  getPurchaseOrderAnalytics: async (): Promise<any> => {
    const response = await api.get('/orders/purchase-orders/analytics/');
    return response.data;
  },

  // Sales Orders
  getSalesOrders: async (): Promise<any[]> => {
    const response = await api.get('/orders/sales-orders/');
    return response.data;
  },

  createSalesOrder: async (order: any): Promise<any> => {
    const response = await api.post('/orders/sales-orders/', order);
    return response.data;
  },

  updateSalesOrder: async (id: string, order: any): Promise<any> => {
    const response = await api.put(`/orders/sales-orders/${id}/`, order);
    return response.data;
  },

  getSalesOrder: async (id: string): Promise<any> => {
    const response = await api.get(`/orders/sales-orders/${id}/`);
    return response.data;
  },

  deleteSalesOrder: async (id: string): Promise<void> => {
    await api.delete(`/orders/sales-orders/${id}/`);
  },

  confirmSalesOrder: async (id: string): Promise<any> => {
    const response = await api.post(`/orders/sales-orders/${id}/confirm/`);
    return response.data;
  },

  shipSalesOrder: async (id: string): Promise<any> => {
    const response = await api.post(`/orders/sales-orders/${id}/ship/`);
    return response.data;
  },

  deliverSalesOrder: async (id: string): Promise<any> => {
    const response = await api.post(`/orders/sales-orders/${id}/deliver/`);
    return response.data;
  },

  cancelSalesOrder: async (id: string): Promise<any> => {
    const response = await api.post(`/orders/sales-orders/${id}/cancel/`);
    return response.data;
  },

  getSalesOrderAnalytics: async (): Promise<any> => {
    const response = await api.get('/orders/sales-orders/analytics/');
    return response.data;
  },

  getRevenueTrends: async (): Promise<any> => {
    const response = await api.get('/orders/sales-orders/revenue_trends/');
    return response.data;
  },
};
