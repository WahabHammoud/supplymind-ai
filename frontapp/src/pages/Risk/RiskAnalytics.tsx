import React, { useState, useEffect } from 'react';
import { riskService } from '../../services/riskService';
import { RiskEvent } from '../../types';
import { 
  ExclamationTriangleIcon, 
  ShieldCheckIcon,
  PlusIcon,
  EyeIcon 
} from '@heroicons/react/24/outline';

const RiskAnalytics: React.FC = () => {
  const [riskEvents, setRiskEvents] = useState<RiskEvent[]>([]);
  const [dashboardStats, setDashboardStats] = useState<{
    totalRiskEvents: number;
    highSeverityEvents: number;
    criticalAnomalies: number;
    activeMitigations: number;
    avgRiskScore: number;
  }>({
    totalRiskEvents: 0,
    highSeverityEvents: 0,
    criticalAnomalies: 0,
    activeMitigations: 0,
    avgRiskScore: 0,
  });
  const [loading, setLoading] = useState(true);
  const [selectedRisk, setSelectedRisk] = useState<RiskEvent | null>(null);

  useEffect(() => {
    fetchData();
  }, []);

  const fetchData = async () => {
    try {
      const [dashboard, risks] = await Promise.all([
        riskService.getDashboardAnalytics(),
        riskService.getRiskEvents(),
      ]);
      
      const risksArray = Array.isArray(risks) ? risks : risks.results || [];
      const dashboardRecentEvents = Array.isArray(dashboard?.recent_events) ? dashboard.recent_events : [];
      setRiskEvents(dashboardRecentEvents.length > 0 ? dashboardRecentEvents : risksArray);
      setDashboardStats({
        totalRiskEvents: Number(dashboard?.total_risk_events || risksArray.length || 0),
        highSeverityEvents: Number(dashboard?.high_severity_events || 0),
        criticalAnomalies: Number(dashboard?.critical_anomalies || 0),
        activeMitigations: Number(dashboard?.active_mitigations || 0),
        avgRiskScore: Number(dashboard?.avg_risk_score || 0),
      });
    } catch (error) {
      console.error('Error fetching risk data:', error);
    } finally {
      setLoading(false);
    }
  };

  const getSeverityColor = (severity: string) => {
    switch (severity) {
      case 'CRITICAL': return 'bg-red-100 text-red-800';
      case 'HIGH': return 'bg-orange-100 text-orange-800';
      case 'MEDIUM': return 'bg-yellow-100 text-yellow-800';
      case 'LOW': return 'bg-green-100 text-green-800';
      default: return 'bg-gray-100 text-gray-800';
    }
  };

  const getStatusColor = (status: string) => {
    switch (status) {
      case 'OPEN': return 'bg-red-100 text-red-800';
      case 'INVESTIGATING': return 'bg-yellow-100 text-yellow-800';
      case 'MITIGATING': return 'bg-blue-100 text-blue-800';
      case 'RESOLVED': return 'bg-green-100 text-green-800';
      case 'CLOSED': return 'bg-gray-100 text-gray-800';
      default: return 'bg-gray-100 text-gray-800';
    }
  };

  const criticalRisks = riskEvents.filter(r => r.severity === 'CRITICAL' && r.status !== 'RESOLVED' && r.status !== 'CLOSED');

  if (loading) {
    return (
      <div className="flex items-center justify-center h-64">
        <div className="text-lg text-gray-600">Loading risk analytics...</div>
      </div>
    );
  }

  return (
    <div>
      <div className="mb-8 flex items-center justify-between">
        <div>
          <h1 className="text-2xl font-bold text-gray-900">Risk Analytics</h1>
          <p className="text-gray-600">Monitor and manage supply chain risks</p>
        </div>
        <button className="btn btn-primary flex items-center">
          <PlusIcon className="h-4 w-4 mr-2" />
          Report Risk
        </button>
      </div>

      {/* Stats Cards */}
      <div className="grid grid-cols-1 gap-5 sm:grid-cols-2 lg:grid-cols-4 mb-8">
        <div className="card">
          <div className="flex items-center">
            <div className="flex-shrink-0 p-3 rounded-lg bg-red-500">
              <ExclamationTriangleIcon className="h-6 w-6 text-white" />
            </div>
            <div className="ml-4">
              <p className="text-sm font-medium text-gray-600">Total Risk Events</p>
              <p className="text-2xl font-semibold text-gray-900">{dashboardStats.totalRiskEvents}</p>
            </div>
          </div>
        </div>

        <div className="card">
          <div className="flex items-center">
            <div className="flex-shrink-0 p-3 rounded-lg bg-orange-500">
              <ExclamationTriangleIcon className="h-6 w-6 text-white" />
            </div>
            <div className="ml-4">
              <p className="text-sm font-medium text-gray-600">High Severity Events</p>
              <p className="text-2xl font-semibold text-gray-900">{dashboardStats.highSeverityEvents}</p>
            </div>
          </div>
        </div>

        <div className="card">
          <div className="flex items-center">
            <div className="flex-shrink-0 p-3 rounded-lg bg-blue-500">
              <ShieldCheckIcon className="h-6 w-6 text-white" />
            </div>
            <div className="ml-4">
              <p className="text-sm font-medium text-gray-600">Mitigations</p>
              <p className="text-2xl font-semibold text-gray-900">{dashboardStats.activeMitigations}</p>
            </div>
          </div>
        </div>

        <div className="card">
          <div className="flex items-center">
            <div className="flex-shrink-0 p-3 rounded-lg bg-green-500">
              <ShieldCheckIcon className="h-6 w-6 text-white" />
            </div>
            <div className="ml-4">
              <p className="text-sm font-medium text-gray-600">Avg Risk Score</p>
              <p className="text-2xl font-semibold text-gray-900">
                {dashboardStats.avgRiskScore.toFixed(2)}
              </p>
            </div>
          </div>
        </div>
      </div>

      {/* Critical Risks Alert */}
      {(dashboardStats.criticalAnomalies > 0 || criticalRisks.length > 0) && (
        <div className="card mb-8 border-l-4 border-red-500 bg-red-50">
          <div className="flex items-center">
            <ExclamationTriangleIcon className="h-6 w-6 text-red-500 mr-3" />
            <div>
              <h3 className="text-lg font-medium text-red-900">Critical Risks Require Immediate Attention</h3>
              <p className="text-red-700">You have {dashboardStats.criticalAnomalies} critical anomaly/risk signal(s) that need immediate action.</p>
            </div>
          </div>
        </div>
      )}

      {/* Recent Risk Events */}
      <div className="card mb-8">
        <h3 className="text-lg font-medium text-gray-900 mb-4">Recent Risk Events</h3>
        <div className="overflow-x-auto">
          <table className="min-w-full divide-y divide-gray-200">
            <thead className="bg-gray-50">
              <tr>
                <th className="px-6 py-3 text-left text-xs font-medium text-gray-500 uppercase tracking-wider">
                  Title
                </th>
                <th className="px-6 py-3 text-left text-xs font-medium text-gray-500 uppercase tracking-wider">
                  Type
                </th>
                <th className="px-6 py-3 text-left text-xs font-medium text-gray-500 uppercase tracking-wider">
                  Severity
                </th>
                <th className="px-6 py-3 text-left text-xs font-medium text-gray-500 uppercase tracking-wider">
                  Status
                </th>
                <th className="px-6 py-3 text-left text-xs font-medium text-gray-500 uppercase tracking-wider">
                  Risk Score
                </th>
                <th className="px-6 py-3 text-left text-xs font-medium text-gray-500 uppercase tracking-wider">
                  Actions
                </th>
              </tr>
            </thead>
            <tbody className="bg-white divide-y divide-gray-200">
              {riskEvents.slice(0, 10).map((risk) => (
                <tr key={risk.id}>
                  <td className="px-6 py-4 whitespace-nowrap text-sm font-medium text-gray-900">
                    {risk.title}
                  </td>
                  <td className="px-6 py-4 whitespace-nowrap text-sm text-gray-500">
                    {risk.risk_type}
                  </td>
                  <td className="px-6 py-4 whitespace-nowrap">
                    <span className={`px-2 inline-flex text-xs leading-5 font-semibold rounded-full ${getSeverityColor(risk.severity)}`}>
                      {risk.severity}
                    </span>
                  </td>
                  <td className="px-6 py-4 whitespace-nowrap">
                    <span className={`px-2 inline-flex text-xs leading-5 font-semibold rounded-full ${getStatusColor(risk.status)}`}>
                      {risk.status}
                    </span>
                  </td>
                  <td className="px-6 py-4 whitespace-nowrap text-sm text-gray-500">
                    {Number(risk.risk_score || 0).toFixed(1)}
                  </td>
                  <td className="px-6 py-4 whitespace-nowrap text-sm font-medium">
                    <button
                      onClick={() => setSelectedRisk(risk)}
                      className="text-primary-600 hover:text-primary-900"
                    >
                      <EyeIcon className="h-4 w-4" />
                    </button>
                  </td>
                </tr>
              ))}
            </tbody>
          </table>
        </div>
      </div>

      {/* Risk Details Modal */}
      {selectedRisk && (
        <div className="fixed inset-0 bg-gray-600 bg-opacity-50 overflow-y-auto h-full w-full z-50">
          <div className="relative top-20 mx-auto p-5 border w-96 shadow-lg rounded-md bg-white">
            <h3 className="text-lg font-bold text-gray-900 mb-4">Risk Details</h3>
            <div className="space-y-3">
              <div>
                <span className="font-medium">Title:</span> {selectedRisk.title}
              </div>
              <div>
                <span className="font-medium">Type:</span> {selectedRisk.risk_type}
              </div>
              <div>
                <span className="font-medium">Severity:</span> 
                <span className={`ml-2 px-2 inline-flex text-xs leading-5 font-semibold rounded-full ${getSeverityColor(selectedRisk.severity)}`}>
                  {selectedRisk.severity}
                </span>
              </div>
              <div>
                <span className="font-medium">Status:</span>
                <span className={`ml-2 px-2 inline-flex text-xs leading-5 font-semibold rounded-full ${getStatusColor(selectedRisk.status)}`}>
                  {selectedRisk.status}
                </span>
              </div>
              <div>
                <span className="font-medium">Risk Score:</span> {Number(selectedRisk.risk_score || 0).toFixed(1)}
              </div>
              <div>
                <span className="font-medium">Description:</span> {selectedRisk.description || 'No description provided'}
              </div>
            </div>
            <div className="flex justify-end mt-6">
              <button
                onClick={() => setSelectedRisk(null)}
                className="btn btn-secondary"
              >
                Close
              </button>
            </div>
          </div>
        </div>
      )}

      {/* Quick Actions */}
      <div className="grid grid-cols-1 gap-6 lg:grid-cols-3">
        <div className="card hover:shadow-md transition-shadow cursor-pointer">
          <div className="flex items-center space-x-3">
            <ExclamationTriangleIcon className="h-8 w-8 text-orange-500" />
            <div>
              <h3 className="text-lg font-medium text-gray-900">Anomalies</h3>
              <p className="text-sm text-gray-600">View detected anomalies</p>
            </div>
          </div>
        </div>

        <div className="card hover:shadow-md transition-shadow cursor-pointer">
          <div className="flex items-center space-x-3">
            <ShieldCheckIcon className="h-8 w-8 text-blue-500" />
            <div>
              <h3 className="text-lg font-medium text-gray-900">Mitigations</h3>
              <p className="text-sm text-gray-600">Manage risk mitigations</p>
            </div>
          </div>
        </div>

        <div className="card hover:shadow-md transition-shadow cursor-pointer">
          <div className="flex items-center space-x-3">
            <ExclamationTriangleIcon className="h-8 w-8 text-green-500" />
            <div>
              <h3 className="text-lg font-medium text-gray-900">Supplier KPIs</h3>
              <p className="text-sm text-gray-600">Monitor supplier performance</p>
            </div>
          </div>
        </div>
      </div>
    </div>
  );
};

export default RiskAnalytics;
