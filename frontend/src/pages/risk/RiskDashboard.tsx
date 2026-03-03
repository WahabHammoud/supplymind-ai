import React, { useState, useEffect } from 'react';
import { AlertTriangle, Shield, TrendingUp, Activity, CheckCircle, XCircle } from 'lucide-react';
import api, { getRiskAssessment } from '../../services/api';

interface RiskEvent {
  id: string;
  title: string;
  severity: 'low' | 'medium' | 'high' | 'critical';
  status: 'active' | 'mitigated' | 'resolved';
  category: string;
  impact: string;
  probability: string;
  created_at: string;
}

const RiskDashboard: React.FC = () => {
  const [risks, setRisks] = useState<RiskEvent[]>([]);
  const [loading, setLoading] = useState(true);
  const [riskStats, setRiskStats] = useState<any>(null);

  useEffect(() => {
    fetchRisks();
  }, []);

  const fetchRisks = async () => {
    try {
      const response = await getRiskAssessment();
      setRisks(response.risks || []);
      setRiskStats(response.statistics || null);
    } catch (error) {
      console.error('Error fetching risks:', error);
    } finally {
      setLoading(false);
    }
  };

  const getSeverityColor = (severity: string) => {
    switch (severity) {
      case 'critical':
        return 'bg-red-100 text-red-800 border-red-200';
      case 'high':
        return 'bg-orange-100 text-orange-800 border-orange-200';
      case 'medium':
        return 'bg-yellow-100 text-yellow-800 border-yellow-200';
      default:
        return 'bg-green-100 text-green-800 border-green-200';
    }
  };

  const getStatusIcon = (status: string) => {
    switch (status) {
      case 'resolved':
        return <CheckCircle className="w-4 h-4 text-green-500" />;
      case 'mitigated':
        return <Shield className="w-4 h-4 text-blue-500" />;
      default:
        return <AlertTriangle className="w-4 h-4 text-red-500" />;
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
        <h1 className="text-2xl font-bold text-gray-900 dark:text-white mb-2">Risk Management Dashboard</h1>
        <p className="text-gray-600 dark:text-gray-300">Monitor and mitigate supply chain risks</p>
      </div>

      {/* Risk Statistics */}
      <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-4 gap-6 mb-6">
        <div className="bg-white dark:bg-gray-800 p-6 rounded-xl shadow-sm border border-gray-200 dark:border-gray-700">
          <div className="flex items-center justify-between mb-2">
            <AlertTriangle className="w-8 h-8 text-red-600" />
          </div>
          <p className="text-sm font-medium text-gray-500 dark:text-gray-400">Active Risks</p>
          <p className="text-2xl font-bold text-gray-900 dark:text-white">
            {risks.filter(r => r.status === 'active').length}
          </p>
        </div>

        <div className="bg-white dark:bg-gray-800 p-6 rounded-xl shadow-sm border border-gray-200 dark:border-gray-700">
          <div className="flex items-center justify-between mb-2">
            <Shield className="w-8 h-8 text-blue-600" />
          </div>
          <p className="text-sm font-medium text-gray-500 dark:text-gray-400">Mitigated</p>
          <p className="text-2xl font-bold text-gray-900 dark:text-white">
            {risks.filter(r => r.status === 'mitigated').length}
          </p>
        </div>

        <div className="bg-white dark:bg-gray-800 p-6 rounded-xl shadow-sm border border-gray-200 dark:border-gray-700">
          <div className="flex items-center justify-between mb-2">
            <Activity className="w-8 h-8 text-purple-600" />
          </div>
          <p className="text-sm font-medium text-gray-500 dark:text-gray-400">Risk Score</p>
          <p className="text-2xl font-bold text-gray-900 dark:text-white">
            {riskStats?.overall_risk_score || 0}
          </p>
        </div>

        <div className="bg-white dark:bg-gray-800 p-6 rounded-xl shadow-sm border border-gray-200 dark:border-gray-700">
          <div className="flex items-center justify-between mb-2">
            <TrendingUp className="w-8 h-8 text-green-600" />
          </div>
          <p className="text-sm font-medium text-gray-500 dark:text-gray-400">Resolved</p>
          <p className="text-2xl font-bold text-gray-900 dark:text-white">
            {risks.filter(r => r.status === 'resolved').length}
          </p>
        </div>
      </div>

      {/* Risk Matrix */}
      <div className="bg-white dark:bg-gray-800 rounded-xl shadow-sm border border-gray-200 dark:border-gray-700 p-6 mb-6">
        <h3 className="text-lg font-semibold text-gray-900 dark:text-white mb-4">Risk Matrix</h3>
        <div className="grid grid-cols-4 gap-4">
          {['low', 'medium', 'high', 'critical'].map(severity => (
            <div key={severity} className="space-y-2">
              <div className={`text-center p-2 rounded-lg font-medium capitalize ${getSeverityColor(severity)}`}>
                {severity}
              </div>
              <div className="space-y-2">
                {risks.filter(r => r.severity === severity).slice(0, 3).map(risk => (
                  <div key={risk.id} className="p-2 bg-gray-50 dark:bg-gray-700/50 rounded text-xs">
                    <p className="font-medium text-gray-900 dark:text-white">{risk.title}</p>
                    <p className="text-gray-500 dark:text-gray-400">{risk.category}</p>
                  </div>
                ))}
              </div>
            </div>
          ))}
        </div>
      </div>

      {/* Risk List */}
      <div className="bg-white dark:bg-gray-800 rounded-xl shadow-sm border border-gray-200 dark:border-gray-700">
        <div className="p-6 border-b border-gray-200 dark:border-gray-700">
          <h3 className="text-lg font-semibold text-gray-900 dark:text-white">All Risks</h3>
        </div>
        <div className="divide-y divide-gray-200 dark:divide-gray-700">
          {risks.map(risk => (
            <div key={risk.id} className="p-6 hover:bg-gray-50 dark:hover:bg-gray-700/50 transition-colors">
              <div className="flex items-start justify-between">
                <div className="flex items-start gap-3">
                  {getStatusIcon(risk.status)}
                  <div>
                    <h4 className="text-sm font-medium text-gray-900 dark:text-white">{risk.title}</h4>
                    <p className="text-sm text-gray-500 dark:text-gray-400 mt-1">{risk.category}</p>
                  </div>
                </div>
                <div className="flex items-center gap-2">
                  <span className={`px-2 py-1 text-xs font-medium rounded-full capitalize ${getSeverityColor(risk.severity)}`}>
                    {risk.severity}
                  </span>
                  <span className="text-xs text-gray-500 dark:text-gray-400">
                    {new Date(risk.created_at).toLocaleDateString()}
                  </span>
                </div>
              </div>
              <div className="mt-3 grid grid-cols-2 gap-4 text-sm">
                <div>
                  <span className="text-gray-500 dark:text-gray-400">Impact: </span>
                  <span className="text-gray-900 dark:text-white">{risk.impact}</span>
                </div>
                <div>
                  <span className="text-gray-500 dark:text-gray-400">Probability: </span>
                  <span className="text-gray-900 dark:text-white">{risk.probability}</span>
                </div>
              </div>
            </div>
          ))}
        </div>
      </div>
    </div>
  );
};

export default RiskDashboard;
