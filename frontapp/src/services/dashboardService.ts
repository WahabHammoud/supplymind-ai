import api from './api';

export const dashboardService = {
  getDashboardData: async (): Promise<any> => {
    const response = await api.get('/dashboard/');
    return response.data;
  },

  getHealthCheck: async (): Promise<any> => {
    const response = await api.get('/health/');
    return response.data;
  },

  getApiInfo: async (): Promise<any> => {
    const response = await api.get('/info/');
    return response.data;
  },

  getForecasts: async (): Promise<any> => {
    const response = await api.get('/forecasts/');
    return response.data;
  },

  getCopilotResponse: async (message: string): Promise<any> => {
    const response = await api.post('/copilot/', { message });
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
