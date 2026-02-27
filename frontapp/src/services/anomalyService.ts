import axios from 'axios';

export interface Anomaly {
  id: string;
  type: string;
  severity: 'low' | 'medium' | 'high' | 'critical';
  confidence?: number | null;
  date: string;
  description: string;
  value?: number | null;
  threshold?: number | null;
  method: string;
  metadata: Record<string, any>;
  priority_rank?: number;
  priority_score?: number;
}

export interface AnomalySummary {
  summary: string;
  key_insights: string[];
  recommendations: string[];
  top_anomalies: Anomaly[];
}

export interface AnomalyData {
  anomalies: Anomaly[];
  summary: {
    detection_summary: any;
    insights: AnomalySummary;
    statistics: any;
  };
  detection_types: {
    demand_anomalies: number;
    inventory_anomalies: number;
    supplier_anomalies: number;
    price_anomalies: number;
  };
}

export interface CustomAnomalyRequest {
  demand_data?: any[];
  inventory_data?: any[];
  supplier_data?: any[];
  supplier_performance_data?: any[];
  price_data?: any[];
  logistics_data?: any[];
  filters?: {
    min_severity?: string;
    start_date?: string;
    end_date?: string;
  };
}

export interface AnomalyStatistics {
  recent_detections: any[];
  trend_data: {
    daily_counts: any[];
    total_detections: number;
    total_anomalies: number;
  };
  summary_stats: {
    avg_anomalies_per_day: number;
    max_anomalies_per_day: number;
    min_anomalies_per_day: number;
    total_days_with_detections: number;
  };
}

const API_BASE_URL = process.env.REACT_APP_API_URL || '/api';

class AnomalyService {
  /**
   * Get comprehensive anomaly detection data
   */
  async getAnomalyDetection(): Promise<AnomalyData> {
    try {
      const response = await axios.get(`${API_BASE_URL}/ai/anomalies/`);
      return response.data;
    } catch (error) {
      console.error('Error fetching anomaly detection data:', error);
      throw error;
    }
  }

  /**
   * Detect anomalies in custom provided data
   */
  async detectCustomAnomalies(request: CustomAnomalyRequest): Promise<{
    anomalies: Anomaly[];
    summary: AnomalySummary;
    statistics: any;
    total_detected: number;
    filtered_count: number;
  }> {
    try {
      const response = await axios.post(`${API_BASE_URL}/ai/anomalies/detect/`, request);
      return response.data;
    } catch (error) {
      console.error('Error detecting custom anomalies:', error);
      throw error;
    }
  }

  /**
   * Get anomaly detection statistics and trends
   */
  async getAnomalyStatistics(): Promise<AnomalyStatistics> {
    try {
      const response = await axios.get(`${API_BASE_URL}/ai/anomalies/statistics/`);
      return response.data;
    } catch (error) {
      console.error('Error fetching anomaly statistics:', error);
      throw error;
    }
  }

  /**
   * Export anomalies to CSV
   */
  async exportAnomaliesToCSV(anomalies: Anomaly[]): Promise<void> {
    try {
      // Create CSV content
      const headers = [
        'ID', 'Type', 'Severity', 'Confidence', 'Date', 'Description', 
        'Value', 'Threshold', 'Method', 'Priority Rank', 'Priority Score'
      ];
      
      const csvContent = [
        headers.join(','),
        ...anomalies.map(anomaly => [
          anomaly.id,
          anomaly.type,
          anomaly.severity,
          anomaly.confidence || '',
          anomaly.date,
          `"${anomaly.description.replace(/"/g, '""')}"`, // Escape quotes in description
          anomaly.value || '',
          anomaly.threshold || '',
          anomaly.method,
          anomaly.priority_rank || '',
          anomaly.priority_score || ''
        ].join(','))
      ].join('\n');

      // Create blob and download
      const blob = new Blob([csvContent], { type: 'text/csv' });
      const url = window.URL.createObjectURL(blob);
      const link = document.createElement('a');
      link.href = url;
      link.download = `anomalies_${new Date().toISOString().split('T')[0]}.csv`;
      document.body.appendChild(link);
      link.click();
      document.body.removeChild(link);
      window.URL.revokeObjectURL(url);
    } catch (error) {
      console.error('Error exporting anomalies to CSV:', error);
      throw error;
    }
  }

  /**
   * Export anomalies to JSON
   */
  async exportAnomaliesToJSON(anomalies: Anomaly[]): Promise<void> {
    try {
      const jsonContent = JSON.stringify(anomalies, null, 2);
      const blob = new Blob([jsonContent], { type: 'application/json' });
      const url = window.URL.createObjectURL(blob);
      const link = document.createElement('a');
      link.href = url;
      link.download = `anomalies_${new Date().toISOString().split('T')[0]}.json`;
      document.body.appendChild(link);
      link.click();
      document.body.removeChild(link);
      window.URL.revokeObjectURL(url);
    } catch (error) {
      console.error('Error exporting anomalies to JSON:', error);
      throw error;
    }
  }

  /**
   * Get anomaly severity distribution
   */
  getSeverityDistribution(anomalies: Anomaly[]): Record<string, number> {
    return anomalies.reduce((acc, anomaly) => {
      acc[anomaly.severity] = (acc[anomaly.severity] || 0) + 1;
      return acc;
    }, {} as Record<string, number>);
  }

  /**
   * Get anomaly type distribution
   */
  getTypeDistribution(anomalies: Anomaly[]): Record<string, number> {
    return anomalies.reduce((acc, anomaly) => {
      acc[anomaly.type] = (acc[anomaly.type] || 0) + 1;
      return acc;
    }, {} as Record<string, number>);
  }

  /**
   * Filter anomalies by criteria
   */
  filterAnomalies(
    anomalies: Anomaly[], 
    filters: {
      severity?: string[];
      type?: string[];
      dateRange?: { start: string; end: string };
      minConfidence?: number;
    }
  ): Anomaly[] {
    return anomalies.filter(anomaly => {
      // Filter by severity
      if (filters.severity && !filters.severity.includes(anomaly.severity)) {
        return false;
      }

      // Filter by type
      if (filters.type && !filters.type.includes(anomaly.type)) {
        return false;
      }

      // Filter by date range
      if (filters.dateRange) {
        const anomalyDate = new Date(anomaly.date);
        const startDate = new Date(filters.dateRange.start);
        const endDate = new Date(filters.dateRange.end);
        if (anomalyDate < startDate || anomalyDate > endDate) {
          return false;
        }
      }

      // Filter by minimum confidence
      if (filters.minConfidence && (!anomaly.confidence || anomaly.confidence < filters.minConfidence)) {
        return false;
      }

      return true;
    });
  }

  /**
   * Sort anomalies by priority
   */
  sortAnomaliesByPriority(anomalies: Anomaly[]): Anomaly[] {
    return [...anomalies].sort((a, b) => {
      // First by severity
      const severityOrder = { critical: 4, high: 3, medium: 2, low: 1 };
      const severityDiff = severityOrder[b.severity] - severityOrder[a.severity];
      if (severityDiff !== 0) return severityDiff;

      // Then by confidence
      const confidenceDiff = (b.confidence || 0) - (a.confidence || 0);
      if (confidenceDiff !== 0) return confidenceDiff;

      // Finally by priority rank if available
      if (a.priority_rank && b.priority_rank) {
        return a.priority_rank - b.priority_rank;
      }

      return 0;
    });
  }

  /**
   * Get anomaly trends over time
   */
  getAnomalyTrends(anomalies: Anomaly[]): Array<{ date: string; count: number }> {
    const groupedByDate = anomalies.reduce((acc, anomaly) => {
      const date = anomaly.date.split('T')[0]; // Get date part only
      acc[date] = (acc[date] || 0) + 1;
      return acc;
    }, {} as Record<string, number>);

    return Object.entries(groupedByDate)
      .map(([date, count]) => ({ date, count }))
      .sort((a, b) => a.date.localeCompare(b.date));
  }

  /**
   * Get top anomalies by severity and confidence
   */
  getTopAnomalies(anomalies: Anomaly[], limit: number = 10): Anomaly[] {
    return this.sortAnomaliesByPriority(anomalies).slice(0, limit);
  }

  /**
   * Calculate anomaly metrics
   */
  calculateMetrics(anomalies: Anomaly[]): {
    total: number;
    critical: number;
    high: number;
    medium: number;
    low: number;
    averageConfidence: number;
    mostCommonType: string;
    mostRecentDate: string;
  } {
    const severityCount = this.getSeverityDistribution(anomalies);
    const typeCount = this.getTypeDistribution(anomalies);
    
    const totalConfidence = anomalies.reduce((sum, a) => sum + (a.confidence || 0), 0);
    const averageConfidence = anomalies.length > 0 ? totalConfidence / anomalies.length : 0;

    const mostCommonType = Object.entries(typeCount)
      .sort(([, a], [, b]) => b - a)[0]?.[0] || 'unknown';

    const mostRecentDate = anomalies
      .map(a => a.date)
      .sort()
      .pop() || '';

    return {
      total: anomalies.length,
      critical: severityCount.critical || 0,
      high: severityCount.high || 0,
      medium: severityCount.medium || 0,
      low: severityCount.low || 0,
      averageConfidence,
      mostCommonType,
      mostRecentDate
    };
  }
}

export const anomalyService = new AnomalyService();
export default anomalyService;
