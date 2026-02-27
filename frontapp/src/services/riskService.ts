import api from './api';
import {
  RiskEvent,
  RiskMitigation,
  AnomalyDetection,
  SupplierKPI,
  PaginatedResponse,
} from '../types';

export const riskService = {
  // Risk Events
  getRiskEvents: async (params?: {
    page?: number;
    page_size?: number;
    severity?: string;
    status?: string;
    risk_type?: string;
  }): Promise<PaginatedResponse<RiskEvent>> => {
    const response = await api.get('/risk-analytics/risk-events/', { params });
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

  patchRiskEvent: async (id: string, event: Partial<RiskEvent>): Promise<RiskEvent> => {
    const response = await api.patch(`/risk-analytics/risk-events/${id}/`, event);
    return response.data;
  },

  deleteRiskEvent: async (id: string): Promise<void> => {
    await api.delete(`/risk-analytics/risk-events/${id}/`);
  },

  calculateRiskScore: async (id: string): Promise<{ risk_score: number; factors: string[] }> => {
    const response = await api.post(`/risk-analytics/risk-events/${id}/calculate-score/`);
    return response.data;
  },

  getRecentRiskEvents: async (days?: number): Promise<RiskEvent[]> => {
    const response = await api.get('/risk-analytics/risk-events/recent/', { 
      params: days ? { days } : {} 
    });
    return response.data;
  },

  // Risk Mitigations
  getRiskMitigations: async (params?: {
    page?: number;
    page_size?: number;
    risk_event_id?: string;
    status?: string;
    action_type?: string;
    assigned_to?: string;
  }): Promise<PaginatedResponse<RiskMitigation>> => {
    const response = await api.get('/risk-analytics/mitigations/', { params });
    return response.data;
  },

  getRiskMitigation: async (id: string): Promise<RiskMitigation> => {
    const response = await api.get(`/risk-analytics/mitigations/${id}/`);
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

  patchRiskMitigation: async (id: string, mitigation: Partial<RiskMitigation>): Promise<RiskMitigation> => {
    const response = await api.patch(`/risk-analytics/mitigations/${id}/`, mitigation);
    return response.data;
  },

  deleteRiskMitigation: async (id: string): Promise<void> => {
    await api.delete(`/risk-analytics/mitigations/${id}/`);
  },

  // Anomaly Detection
  getAnomalies: async (params?: {
    page?: number;
    page_size?: number;
    anomaly_type?: string;
    confidence_level?: string;
    entity_type?: string;
    is_investigated?: boolean;
  }): Promise<PaginatedResponse<AnomalyDetection>> => {
    const response = await api.get('/risk-analytics/anomalies/', { params });
    return response.data;
  },

  getAnomaly: async (id: string): Promise<AnomalyDetection> => {
    const response = await api.get(`/risk-analytics/anomalies/${id}/`);
    return response.data;
  },

  createAnomaly: async (anomaly: Partial<AnomalyDetection>): Promise<AnomalyDetection> => {
    const response = await api.post('/risk-analytics/anomalies/', anomaly);
    return response.data;
  },

  updateAnomaly: async (id: string, anomaly: Partial<AnomalyDetection>): Promise<AnomalyDetection> => {
    const response = await api.put(`/risk-analytics/anomalies/${id}/`, anomaly);
    return response.data;
  },

  patchAnomaly: async (id: string, anomaly: Partial<AnomalyDetection>): Promise<AnomalyDetection> => {
    const response = await api.patch(`/risk-analytics/anomalies/${id}/`, anomaly);
    return response.data;
  },

  deleteAnomaly: async (id: string): Promise<void> => {
    await api.delete(`/risk-analytics/anomalies/${id}/`);
  },

  getCriticalAnomalies: async (): Promise<AnomalyDetection[]> => {
    const response = await api.get('/risk-analytics/anomalies/critical/');
    return response.data;
  },

  getAnomaliesBySupplier: async (supplierId: string): Promise<AnomalyDetection[]> => {
    const response = await api.get(`/risk-analytics/anomalies/by-supplier/${supplierId}/`);
    return response.data;
  },

  detectAnomalies: async (params: {
    entity_type: string;
    entity_id?: string;
    period_start: string;
    period_end: string;
    features?: string[];
  }): Promise<AnomalyDetection[]> => {
    const response = await api.post('/risk-analytics/anomalies/detect/', params);
    return response.data;
  },

  // Supplier KPIs
  getSupplierKPIs: async (params?: {
    page?: number;
    page_size?: number;
    supplier_id?: string;
    kpi_type?: string;
    period_start?: string;
    period_end?: string;
  }): Promise<PaginatedResponse<SupplierKPI>> => {
    const response = await api.get('/risk-analytics/supplier-kpis/', { params });
    return response.data;
  },

  getSupplierKPI: async (id: string): Promise<SupplierKPI> => {
    const response = await api.get(`/risk-analytics/supplier-kpis/${id}/`);
    return response.data;
  },

  createSupplierKPI: async (kpi: Partial<SupplierKPI>): Promise<SupplierKPI> => {
    const response = await api.post('/risk-analytics/supplier-kpis/', kpi);
    return response.data;
  },

  updateSupplierKPI: async (id: string, kpi: Partial<SupplierKPI>): Promise<SupplierKPI> => {
    const response = await api.put(`/risk-analytics/supplier-kpis/${id}/`, kpi);
    return response.data;
  },

  patchSupplierKPI: async (id: string, kpi: Partial<SupplierKPI>): Promise<SupplierKPI> => {
    const response = await api.patch(`/risk-analytics/supplier-kpis/${id}/`, kpi);
    return response.data;
  },

  deleteSupplierKPI: async (id: string): Promise<void> => {
    await api.delete(`/risk-analytics/supplier-kpis/${id}/`);
  },

  getSupplierKPISummary: async (supplier_id?: string): Promise<{
    supplier_id: string;
    overall_score: number;
    kpi_breakdown: Array<{
      kpi_type: string;
      current_value: number;
      target_value: number;
      performance_ratio: number;
      trend: string;
    }>;
    period_start: string;
    period_end: string;
  }> => {
    const response = await api.get('/risk-analytics/supplier-kpis/summary/', {
      params: supplier_id ? { supplier_id } : {}
    });
    return response.data;
  },

  // Analytics
  getDashboardAnalytics: async (params?: {
    period_start?: string;
    period_end?: string;
    risk_types?: string[];
    include_predictions?: boolean;
  }): Promise<any> => {
    const response = await api.get('/risk-analytics/analytics/dashboard/', { params });
    return response.data;
  },

  queryAnalytics: async (query: {
    metric:
      | 'risk_events_count'
      | 'risk_score_avg'
      | 'supplier_performance'
      | 'anomaly_detection_count'
      | 'mitigation_effectiveness'
      | 'trend_analysis'
      | 'risk_distribution';
    entity_type?: 'supplier' | 'product' | 'order' | 'global';
    entity_id?: string;
    time_period?: '7d' | '30d' | '90d' | '180d' | '365d' | 'all';
    aggregation?: 'day' | 'week' | 'month' | 'quarter';
  }): Promise<any> => {
    const payload = {
      metric: query.metric,
      entity_type: query.entity_type ?? 'global',
      entity_id: query.entity_id ?? '',
      time_period: query.time_period ?? '30d',
      aggregation: query.aggregation ?? 'day',
    };
    const response = await api.post('/risk-analytics/analytics/query/', payload);
    return response.data;
  },
};
