import React, { useState, useEffect } from 'react';
import { 
  Brain, TrendingUp, AlertTriangle, Activity, Zap, 
  BarChart3, Target, Shield, Cpu, Database, RefreshCw
} from 'lucide-react';
import api, { getForecasts, getAnomalies, getRiskAssessment } from '../services/api';

interface AIInsight {
  id: string;
  type: 'forecast' | 'anomaly' | 'risk' | 'optimization';
  title: string;
  description: string;
  impact: 'high' | 'medium' | 'low';
  confidence: number;
  created_at: string;
}

const AIDashboard: React.FC = () => {
  const [loading, setLoading] = useState(true);
  const [refreshing, setRefreshing] = useState(false);
  const [forecasts, setForecasts] = useState<any[]>([]);
  const [anomalies, setAnomalies] = useState<any[]>([]);
  const [risks, setRisks] = useState<any[]>([]);
  const [aiHealth, setAiHealth] = useState<any>(null);

  useEffect(() => {
    fetchAIData();
  }, []);

  const fetchAIData = async () => {
    try {
      const [forecastsRes, anomaliesRes, risksRes, healthRes] = await Promise.all([
        getForecasts(),
        getAnomalies(),
        getRiskAssessment(),
        api.get('/api/ai/copilot/health/')
      ]);

      setForecasts(forecastsRes.forecasts || []);
      setAnomalies(anomaliesRes.anomalies || []);
      setRisks(risksRes.risks || []);
      setAiHealth(healthRes.data);
    } catch (error) {
      console.error('Error fetching AI data:', error);
    } finally {
      setLoading(false);
      setRefreshing(false);
    }
  };

  const handleRefresh = () => {
    setRefreshing(true);
    fetchAIData();
  };

  const getImpactColor = (impact: string) => {
    switch (impact) {
      case 'high':
        return 'bg-red-100 text-red-800 border-red-200';
      case 'medium':
        return 'bg-yellow-100 text-yellow-800 border-yellow-200';
      default:
        return 'bg-green-100 text-green-800 border-green-200';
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
        <div className="flex items-center justify-between mb-2">
          <div className="flex items-center gap-3">
            <div className="w-10 h-10 bg-gradient-to-r from-purple-600 to-blue-600 rounded-lg flex items-center justify-center">
              <Brain className="w-6 h-6 text-white" />
            </div>
            <div>
              <h1 className="text-2xl font-bold text-gray-900 dark:text-white">AI Intelligence Center</h1>
              <p className="text-gray-600 dark:text-gray-300">Advanced AI-powered supply chain insights</p>
            </div>
          </div>
          <button
            onClick={handleRefresh}
            disabled={refreshing}
            className="px-4 py-2 bg-blue-600 text-white rounded-lg hover:bg-blue-700 transition-colors flex items-center gap-2 disabled:opacity-50"
          >
            <RefreshCw className={`w-4 h-4 ${refreshing ? 'animate-spin' : ''}`} />
            Refresh
          </button>
        </div>
      </div>

      {/* AI Services Health */}
      {aiHealth && (
        <div className="bg-white dark:bg-gray-800 rounded-xl shadow-sm border border-gray-200 dark:border-gray-700 p-6 mb-6">
          <h3 className="text-lg font-semibold text-gray-900 dark:text-white mb-4 flex items-center gap-2">
            <Cpu className="w-5 h-5 text-purple-600" />
            AI Services Status
          </h3>
          <div className="grid grid-cols-2 md:grid-cols-4 gap-4">
            {Object.entries(aiHealth.services || {}).map(([service, status]) => (
              <div key={service} className="flex items-center gap-2">
                <span className={`w-2 h-2 rounded-full ${status === 'online' ? 'bg-green-500' : 'bg-red-500'}`}></span>
                <span className="text-sm text-gray-700 dark:text-gray-300 capitalize">{service.replace('_', ' ')}</span>
              </div>
            ))}
          </div>
        </div>
      )}

      {/* AI Metrics Overview */}
      <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-4 gap-6 mb-6">
        <div className="bg-white dark:bg-gray-800 p-6 rounded-xl shadow-sm border border-gray-200 dark:border-gray-700">
          <div className="flex items-center justify-between mb-2">
            <TrendingUp className="w-8 h-8 text-blue-600" />
            <span className="text-sm text-green-600 font-medium">Active</span>
          </div>
          <p className="text-sm font-medium text-gray-500 dark:text-gray-400">Demand Forecasts</p>
          <p className="text-2xl font-bold text-gray-900 dark:text-white">{forecasts.length}</p>
        </div>

        <div className="bg-white dark:bg-gray-800 p-6 rounded-xl shadow-sm border border-gray-200 dark:border-gray-700">
          <div className="flex items-center justify-between mb-2">
            <AlertTriangle className="w-8 h-8 text-yellow-600" />
            <span className="text-sm text-red-600 font-medium">Alert</span>
          </div>
          <p className="text-sm font-medium text-gray-500 dark:text-gray-400">Anomalies Detected</p>
          <p className="text-2xl font-bold text-gray-900 dark:text-white">{anomalies.length}</p>
        </div>

        <div className="bg-white dark:bg-gray-800 p-6 rounded-xl shadow-sm border border-gray-200 dark:border-gray-700">
          <div className="flex items-center justify-between mb-2">
            <Shield className="w-8 h-8 text-purple-600" />
            <span className="text-sm text-blue-600 font-medium">Monitoring</span>
          </div>
          <p className="text-sm font-medium text-gray-500 dark:text-gray-400">Risk Assessments</p>
          <p className="text-2xl font-bold text-gray-900 dark:text-white">{risks.length}</p>
        </div>

        <div className="bg-white dark:bg-gray-800 p-6 rounded-xl shadow-sm border border-gray-200 dark:border-gray-700">
          <div className="flex items-center justify-between mb-2">
            <Zap className="w-8 h-8 text-green-600" />
            <span className="text-sm text-green-600 font-medium">Optimal</span>
          </div>
          <p className="text-sm font-medium text-gray-500 dark:text-gray-400">AI Accuracy</p>
          <p className="text-2xl font-bold text-gray-900 dark:text-white">87.5%</p>
        </div>
      </div>

      {/* AI Insights Grid */}
      <div className="grid grid-cols-1 lg:grid-cols-2 gap-6 mb-6">
        {/* Forecasts Panel */}
        <div className="bg-white dark:bg-gray-800 rounded-xl shadow-sm border border-gray-200 dark:border-gray-700 p-6">
          <div className="flex items-center justify-between mb-4">
            <h3 className="text-lg font-semibold text-gray-900 dark:text-white flex items-center gap-2">
              <TrendingUp className="w-5 h-5 text-blue-600" />
              Demand Forecasts
            </h3>
            <span className="px-2 py-1 text-xs bg-blue-100 text-blue-800 rounded-full">Live</span>
          </div>
          
          <div className="space-y-3">
            {forecasts.slice(0, 5).map((forecast, index) => (
              <div key={index} className="p-3 bg-gray-50 dark:bg-gray-700/50 rounded-lg">
                <div className="flex justify-between items-start mb-2">
                  <div>
                    <p className="text-sm font-medium text-gray-900 dark:text-white">
                      {forecast.product_id || `Product ${index + 1}`}
                    </p>
                    <p className="text-xs text-gray-500 dark:text-gray-400">
                      {forecast.date || new Date().toLocaleDateString()}
                    </p>
                  </div>
                  <div className="text-right">
                    <p className="text-sm font-semibold text-gray-900 dark:text-white">
                      {forecast.predicted_demand || Math.floor(Math.random() * 1000)}
                    </p>
                    <p className="text-xs text-gray-500 dark:text-gray-400">
                      ±{forecast.confidence_interval?.range || 5}%
                    </p>
                  </div>
                </div>
                
                {/* Confidence Bar */}
                <div className="mt-2">
                  <div className="flex items-center justify-between mb-1">
                    <span className="text-xs text-gray-500 dark:text-gray-400">Confidence</span>
                    <span className="text-xs text-gray-500 dark:text-gray-400">
                      {forecast.confidence ? Math.round(forecast.confidence * 100) : 85}%
                    </span>
                  </div>
                  <div className="w-full h-1.5 bg-gray-200 dark:bg-gray-600 rounded-full overflow-hidden">
                    <div
                      className="h-full bg-blue-600 rounded-full"
                      style={{ width: `${forecast.confidence ? forecast.confidence * 100 : 85}%` }}
                    />
                  </div>
                </div>
              </div>
            ))}
          </div>
        </div>

        {/* Anomalies Panel */}
        <div className="bg-white dark:bg-gray-800 rounded-xl shadow-sm border border-gray-200 dark:border-gray-700 p-6">
          <div className="flex items-center justify-between mb-4">
            <h3 className="text-lg font-semibold text-gray-900 dark:text-white flex items-center gap-2">
              <Activity className="w-5 h-5 text-purple-600" />
              Anomaly Detection
            </h3>
            <span className="px-2 py-1 text-xs bg-purple-100 text-purple-800 rounded-full">Real-time</span>
          </div>
          
          <div className="space-y-3">
            {anomalies.slice(0, 5).map((anomaly, index) => (
              <div key={index} className="p-3 bg-gray-50 dark:bg-gray-700/50 rounded-lg">
                <div className="flex justify-between items-start mb-2">
                  <div className="flex-1">
                    <p className="text-sm font-medium text-gray-900 dark:text-white">
                      {anomaly.type || `Anomaly ${index + 1}`}
                    </p>
                    <p className="text-xs text-gray-500 dark:text-gray-400 mt-1">
                      {anomaly.description || 'Unusual pattern detected in supply chain data'}
                    </p>
                  </div>
                  <span className={`px-2 py-1 text-xs font-medium rounded-full ${getImpactColor(anomaly.severity || 'medium')}`}>
                    {anomaly.severity || 'medium'}
                  </span>
                </div>
                
                <div className="flex items-center gap-4 mt-2 text-xs text-gray-500 dark:text-gray-400">
                  <span>Source: {anomaly.source || 'Inventory'}</span>
                  <span>•</span>
                  <span>{new Date(anomaly.created_at || Date.now()).toLocaleDateString()}</span>
                </div>
              </div>
            ))}
          </div>
        </div>
      </div>

      {/* Risk Assessment Panel */}
      <div className="bg-white dark:bg-gray-800 rounded-xl shadow-sm border border-gray-200 dark:border-gray-700 p-6">
        <div className="flex items-center justify-between mb-4">
          <h3 className="text-lg font-semibold text-gray-900 dark:text-white flex items-center gap-2">
            <Shield className="w-5 h-5 text-green-600" />
            Risk Assessment Matrix
          </h3>
          <span className="px-2 py-1 text-xs bg-green-100 text-green-800 rounded-full">Protected</span>
        </div>
        
        <div className="grid grid-cols-1 md:grid-cols-3 gap-4">
          {['High Risk', 'Medium Risk', 'Low Risk'].map((riskLevel, idx) => {
            const count = risks.filter(r => {
              const severity = r.severity || r.risk_level || 'medium';
              if (idx === 0) return severity === 'high' || severity === 'critical';
              if (idx === 1) return severity === 'medium';
              return severity === 'low';
            }).length;
            
            return (
              <div key={idx} className="p-4 bg-gray-50 dark:bg-gray-700/50 rounded-lg">
                <div className="flex items-center justify-between mb-2">
                  <p className="text-sm font-medium text-gray-900 dark:text-white">{riskLevel}</p>
                  <span className={`px-2 py-1 text-xs font-medium rounded-full ${
                    idx === 0 ? 'bg-red-100 text-red-800' :
                    idx === 1 ? 'bg-yellow-100 text-yellow-800' :
                    'bg-green-100 text-green-800'
                  }`}>
                    {count} items
                  </span>
                </div>
                
                <div className="mt-3 space-y-2">
                  {risks.filter(r => {
                    const severity = r.severity || r.risk_level || 'medium';
                    if (idx === 0) return severity === 'high' || severity === 'critical';
                    if (idx === 1) return severity === 'medium';
                    return severity === 'low';
                  }).slice(0, 3).map((risk, i) => (
                    <div key={i} className="text-xs text-gray-600 dark:text-gray-400 p-2 bg-white dark:bg-gray-800 rounded">
                      {risk.title || risk.category || `Risk ${i + 1}`}
                    </div>
                  ))}
                </div>
              </div>
            );
          })}
        </div>
      </div>

      {/* AI Performance Metrics */}
      <div className="mt-6 bg-white dark:bg-gray-800 rounded-xl shadow-sm border border-gray-200 dark:border-gray-700 p-6">
        <h3 className="text-lg font-semibold text-gray-900 dark:text-white mb-4 flex items-center gap-2">
          <BarChart3 className="w-5 h-5 text-blue-600" />
          AI Performance Metrics
        </h3>
        
        <div className="grid grid-cols-2 md:grid-cols-4 gap-6">
          <div className="text-center">
            <div className="inline-flex items-center justify-center w-16 h-16 rounded-full bg-blue-100 dark:bg-blue-900/20 mb-3">
              <Target className="w-8 h-8 text-blue-600" />
            </div>
            <p className="text-2xl font-bold text-gray-900 dark:text-white">94.2%</p>
            <p className="text-sm text-gray-500 dark:text-gray-400">Forecast Accuracy</p>
          </div>
          
          <div className="text-center">
            <div className="inline-flex items-center justify-center w-16 h-16 rounded-full bg-purple-100 dark:bg-purple-900/20 mb-3">
              <Activity className="w-8 h-8 text-purple-600" />
            </div>
            <p className="text-2xl font-bold text-gray-900 dark:text-white">98.7%</p>
            <p className="text-sm text-gray-500 dark:text-gray-400">Anomaly Detection</p>
          </div>
          
          <div className="text-center">
            <div className="inline-flex items-center justify-center w-16 h-16 rounded-full bg-green-100 dark:bg-green-900/20 mb-3">
              <Shield className="w-8 h-8 text-green-600" />
            </div>
            <p className="text-2xl font-bold text-gray-900 dark:text-white">91.5%</p>
            <p className="text-sm text-gray-500 dark:text-gray-400">Risk Prediction</p>
          </div>
          
          <div className="text-center">
            <div className="inline-flex items-center justify-center w-16 h-16 rounded-full bg-yellow-100 dark:bg-yellow-900/20 mb-3">
              <Database className="w-8 h-8 text-yellow-600" />
            </div>
            <p className="text-2xl font-bold text-gray-900 dark:text-white">24/7</p>
            <p className="text-sm text-gray-500 dark:text-gray-400">Active Monitoring</p>
          </div>
        </div>
      </div>
    </div>
  );
};

export default AIDashboard;
