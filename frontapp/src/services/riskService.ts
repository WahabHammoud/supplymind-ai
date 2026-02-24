import api from './api';
import {
  RiskEvent,
  RiskMitigation,
  AnomalyDetection,
  SupplierKPI,
} from '../types';

export const riskService = {
  // Risk Events
  getRiskEvents: async (): Promise<RiskEvent[]> => {
    const response = await api.get('/risk-analytics/risk-events/');
    return response.data;
  },

  getRiskEvent: async (id: string): Promise<RiskEvent> => {
    const response = await api.get(`/risk-analytics/risk-events/${id}/`);
    return response.data;
  },

  createRiskEvent: async (event: Partial<RiskEvent>): Promise<RiskEvent> => {
    const response = await api.post('/risk-analytics/risk-events/', event);
    return response.data;
  },

  updateRiskEvent: async (id: string, event: Partial<RiskEvent>): Promise<RiskEvent> => {
    const response = await api.put(`/risk-analytics/risk-events/${id}/`, event);
    return response.data;
  },

  calculateRiskScore: async (id: string): Promise<RiskEvent> => {
    const response = await api.post(`/risk-analytics/risk-events/${id}/calculate-score/`);
    return response.data;
  },

  getRecentRiskEvents: async (): Promise<RiskEvent[]> => {
    const response = await api.get('/risk-analytics/risk-events/recent/');
    return response.data;
  },

  // Risk Mitigations
  getRiskMitigations: async (): Promise<RiskMitigation[]> => {
    const response = await api.get('/risk-analytics/mitigations/');
    return response.data;
  },

  createRiskMitigation: async (mitigation: Partial<RiskMitigation>): Promise<RiskMitigation> => {
    const response = await api.post('/risk-analytics/mitigations/', mitigation);
    return response.data;
  },

  updateRiskMitigation: async (id: string, mitigation: Partial<RiskMitigation>): Promise<RiskMitigation> => {
    const response = await api.put(`/risk-analytics/mitigations/${id}/`, mitigation);
    return response.data;
  },

  // Anomaly Detection
  getAnomalies: async (): Promise<AnomalyDetection[]> => {
    const response = await api.get('/risk-analytics/anomalies/');
    return response.data;
  },

  getCriticalAnomalies: async (): Promise<AnomalyDetection[]> => {
    const response = await api.get('/risk-analytics/anomalies/critical/');
    return response.data;
  },

  getAnomaliesBySupplier: async (supplierId: string): Promise<AnomalyDetection[]> => {
    const response = await api.get(`/risk-analytics/anomalies/by-supplier/${supplierId}/`);
    return response.data;
  },

  detectAnomalies: async (data: Partial<AnomalyDetection>): Promise<AnomalyDetection> => {
    const response = await api.post('/risk-analytics/anomalies/detect/', data);
    return response.data;
  },

  // Supplier KPIs
  getSupplierKPIs: async (): Promise<SupplierKPI[]> => {
    const response = await api.get('/risk-analytics/supplier-kpis/');
    return response.data;
  },

  createSupplierKPI: async (kpi: Partial<SupplierKPI>): Promise<SupplierKPI> => {
    const response = await api.post('/risk-analytics/supplier-kpis/', kpi);
    return response.data;
  },

  getSupplierKPISummary: async (): Promise<SupplierKPI[]> => {
    const response = await api.get('/risk-analytics/supplier-kpis/summary/');
    return response.data;
  },

  // Analytics
  getDashboardAnalytics: async (): Promise<any> => {
    const response = await api.get('/risk-analytics/analytics/dashboard/');
    return response.data;
  },

  queryAnalytics: async (query: any): Promise<any> => {
    const response = await api.post('/risk-analytics/analytics/query/', query);
    return response.data;
  },
};
