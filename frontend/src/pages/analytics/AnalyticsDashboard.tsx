import React, { useState, useEffect } from 'react';
import { BarChart3, TrendingUp, TrendingDown, Activity, Zap, Calendar } from 'lucide-react';
import api, { getForecasts, getAnomalies } from '../../services/api';

const AnalyticsDashboard: React.FC = () => {
  const [loading, setLoading] = useState(true);
  const [forecasts, setForecasts] = useState<any[]>([]);
  const [anomalies, setAnomalies] = useState<any[]>([]);
  const [analytics, setAnalytics] = useState<any>(null);

  useEffect(() => {
    fetchAnalytics();
  }, []);

  const fetchAnalytics = async () => {
    try {
      const [forecastsRes, anomaliesRes, analyticsRes] = await Promise.all([
        getForecasts(),
        getAnomalies(),
        api.get('/api/risk-analytics/analytics/dashboard/')
      ]);

      setForecasts(forecastsRes.forecasts || []);
      setAnomalies(anomaliesRes.anomalies || []);
      setAnalytics(analyticsRes.data);
    } catch (error) {
      console.error('Error fetching analytics:', error);
    } finally {
      setLoading(false);
    }
  };

  if (loading) {
    return (
      <div className="flex items-center justify-center h-64">
        <div className="w-8 h-8 border-4 border-blue-600 border-t-transparent rounded-full animate-spin"></div>
      </div>
    );
  }

  return (
    <div className="p-6">
      <div className="mb-6">
        <h1 className="text-2xl font-bold text-gray-900 dark:text-white mb-2">Analytics Dashboard</h1>
        <p className="text-gray-600 dark:text-gray-300">Comprehensive supply chain analytics and insights</p>
      </div>

      {/* KPI Cards */}
      <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-4 gap-6 mb-6">
        <div className="bg-white dark:bg-gray-800 p-6 rounded-xl shadow-sm border border-gray-200 dark:border-gray-700">
          <div className="flex items-center justify-between mb-2">
            <BarChart3 className="w-8 h-8 text-blue-600" />
            <span className="text-sm text-green-600 font-medium">+12%</span>
          </div>
          <p className="text-sm font-medium text-gray-500 dark:text-gray-400">Forecast Accuracy</p>
          <p className="text-2xl font-bold text-gray-900 dark:text-white">87.5%</p>
        </div>

        <div className="bg-white dark:bg-gray-800 p-6 rounded-xl shadow-sm border border-gray-200 dark:border-gray-700">
          <div className="flex items-center justify-between mb-2">
            <Activity className="w-8 h-8 text-purple-600" />
            <span className="text-sm text-red-600 font-medium">-5%</span>
          </div>
          <p className="text-sm font-medium text-gray-500 dark:text-gray-400">Anomalies Detected</p>
          <p className="text-2xl font-bold text-gray-900 dark:text-white">{anomalies.length}</p>
        </div>

        <div className="bg-white dark:bg-gray-800 p-6 rounded-xl shadow-sm border border-gray-200 dark:border-gray-700">
          <div className="flex items-center justify-between mb-2">
            <TrendingUp className="w-8 h-8 text-green-600" />
            <span className="text-sm text-green-600 font-medium">+8%</span>
          </div>
          <p className="text-sm font-medium text-gray-500 dark:text-gray-400">Demand Trend</p>
          <p className="text-2xl font-bold text-gray-900 dark:text-white">Growing</p>
        </div>

        <div className="bg-white dark:bg-gray-800 p-6 rounded-xl shadow-sm border border-gray-200 dark:border-gray-700">
          <div className="flex items-center justify-between mb-2">
            <Zap className="w-8 h-8 text-yellow-600" />
            <span className="text-sm text-green-600 font-medium">Active</span>
          </div>
          <p className="text-sm font-medium text-gray-500 dark:text-gray-400">AI Insights</p>
          <p className="text-2xl font-bold text-gray-900 dark:text-white">24</p>
        </div>
      </div>

      {/* Forecasts Section */}
      <div className="grid grid-cols-1 lg:grid-cols-2 gap-6 mb-6">
        <div className="bg-white dark:bg-gray-800 rounded-xl shadow-sm border border-gray-200 dark:border-gray-700 p-6">
          <h3 className="text-lg font-semibold text-gray-900 dark:text-white mb-4 flex items-center gap-2">
            <TrendingUp className="w-5 h-5 text-blue-600" />
            Demand Forecasts
          </h3>
          <div className="space-y-3">
            {forecasts.slice(0, 5).map((forecast, index) => (
              <div key={index} className="flex justify-between items-center p-3 bg-gray-50 dark:bg-gray-700/50 rounded-lg">
                <div>
                  <p className="text-sm font-medium text-gray-900 dark:text-white">{forecast.date}</p>
                  <p className="text-xs text-gray-500 dark:text-gray-400">{forecast.product_id}</p>
                </div>
                <div className="text-right">
                  <p className="text-sm font-semibold text-gray-900 dark:text-white">{forecast.predicted_demand}</p>
                  <p className="text-xs text-gray-500 dark:text-gray-400">±{forecast.confidence_interval?.range || 5}</p>
                </div>
              </div>
            ))}
          </div>
        </div>

        {/* Anomalies Section */}
        <div className="bg-white dark:bg-gray-800 rounded-xl shadow-sm border border-gray-200 dark:border-gray-700 p-6">
          <h3 className="text-lg font-semibold text-gray-900 dark:text-white mb-4 flex items-center gap-2">
            <Activity className="w-5 h-5 text-purple-600" />
            Recent Anomalies
          </h3>
          <div className="space-y-3">
            {anomalies.slice(0, 5).map((anomaly, index) => (
              <div key={index} className="p-3 bg-gray-50 dark:bg-gray-700/50 rounded-lg">
                <div className="flex justify-between items-start mb-2">
                  <p className="text-sm font-medium text-gray-900 dark:text-white">{anomaly.type}</p>
                  <span className={`px-2 py-1 text-xs font-medium rounded-full ${
                    anomaly.severity === 'high' ? 'bg-red-100 text-red-800' :
                    anomaly.severity === 'medium' ? 'bg-yellow-100 text-yellow-800' :
                    'bg-green-100 text-green-800'
                  }`}>
                    {anomaly.severity}
                  </span>
                </div>
                <p className="text-xs text-gray-500 dark:text-gray-400">{anomaly.description}</p>
              </div>
            ))}
          </div>
        </div>
      </div>

      {/* Analytics Charts Placeholder */}
      <div className="bg-white dark:bg-gray-800 rounded-xl shadow-sm border border-gray-200 dark:border-gray-700 p-6">
        <h3 className="text-lg font-semibold text-gray-900 dark:text-white mb-4">Performance Metrics</h3>
        <div className="grid grid-cols-1 md:grid-cols-3 gap-6">
          <div className="text-center p-4 bg-gray-50 dark:bg-gray-700/50 rounded-lg">
            <p className="text-3xl font-bold text-blue-600">94.2%</p>
            <p className="text-sm text-gray-500 dark:text-gray-400 mt-1">On-time Delivery</p>
          </div>
          <div className="text-center p-4 bg-gray-50 dark:bg-gray-700/50 rounded-lg">
            <p className="text-3xl font-bold text-green-600">98.7%</p>
            <p className="text-sm text-gray-500 dark:text-gray-400 mt-1">Order Accuracy</p>
          </div>
          <div className="text-center p-4 bg-gray-50 dark:bg-gray-700/50 rounded-lg">
            <p className="text-3xl font-bold text-purple-600">12.4</p>
            <p className="text-sm text-gray-500 dark:text-gray-400 mt-1">Inventory Turns</p>
          </div>
        </div>
      </div>
    </div>
  );
};

export default AnalyticsDashboard;
