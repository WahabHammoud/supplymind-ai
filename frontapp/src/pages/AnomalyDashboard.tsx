import React, { useState, useEffect } from 'react';
import {
  ExclamationTriangleIcon,
  ArrowTrendingUpIcon,
  CubeIcon,
  UserGroupIcon,
  CurrencyDollarIcon,
  EyeIcon,
  CheckCircleIcon,
  ArrowPathIcon,
  ArrowDownTrayIcon,
  BellIcon,
} from '@heroicons/react/24/outline';
import AnomalyCard from '../components/AnomalyCard';
import AnomalyDetailsModal from '../components/AnomalyDetailsModal';

interface Anomaly {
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

interface AnomalySummary {
  summary: string;
  key_insights: string[];
  recommendations: string[];
  top_anomalies: Anomaly[];
}

interface AnomalyData {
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
    logistics_anomalies: number;
  };
  data_sources?: {
    demand_records: number;
    inventory_items: number;
    suppliers: number;
    price_records: number;
    logistics_records: number;
  };
  mongodb_stats?: {
    [key: string]: number;
  };
}

const AnomalyDashboard: React.FC = () => {
  const [anomalyData, setAnomalyData] = useState<AnomalyData | null>(null);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState<string | null>(null);
  const [selectedSeverity, setSelectedSeverity] = useState<string>('all');
  const [selectedType, setSelectedType] = useState<string>('all');
  const [activeTab, setActiveTab] = useState<string>('anomalies');
  const [selectedAnomaly, setSelectedAnomaly] = useState<Anomaly | null>(null);
  const [isModalOpen, setIsModalOpen] = useState(false);
  const [notifications, setNotifications] = useState<any[]>([]);
  const [showNotifications, setShowNotifications] = useState(false);

  useEffect(() => {
    fetchAnomalyData();
    fetchNotifications();
  }, []);

  const fetchNotifications = async () => {
    try {
      const response = await fetch('/api/risk-analytics/notifications/unread/');
      if (response.ok) {
        const data = await response.json();
        setNotifications(data);
      }
    } catch (err) {
      console.error('Failed to fetch notifications:', err);
    }
  };

  const markNotificationAsRead = async (notificationId: string) => {
    try {
      await fetch(`/api/risk-analytics/notifications/${notificationId}/mark_read/`, {
        method: 'POST'
      });
      // Remove from local state
      setNotifications(prev => prev.filter(n => n.id !== notificationId));
    } catch (err) {
      console.error('Failed to mark notification as read:', err);
    }
  };

  const normalizeValue = (value: string | undefined | null): string =>
    String(value || '')
      .trim()
      .toLowerCase()
      .replace(/\s+/g, '_');

  const formatTypeLabel = (type: string): string =>
    type
      .replace(/_/g, ' ')
      .replace(/\b\w/g, (char) => char.toUpperCase());

  const fetchAnomalyData = async () => {
    try {
      setLoading(true);
      const response = await fetch('/api/risk-analytics/anomalies/dashboard/');

      if (!response.ok) {
        throw new Error(`Failed to fetch anomaly data: ${response.status} ${response.statusText}`);
      }

      const data = await response.json();
      setAnomalyData(data);
    } catch (err) {
      setError(err instanceof Error ? err.message : 'An error occurred');
    } finally {
      setLoading(false);
    }
  };

  const handleViewDetails = (anomaly: Anomaly) => {
    setSelectedAnomaly(anomaly);
    setIsModalOpen(true);
  };

  const handleCloseModal = () => {
    setIsModalOpen(false);
    setSelectedAnomaly(null);
  };

  const severityOptions = ['critical', 'high', 'medium', 'low'];
  const summaryTypeKeys = Object.keys(
    anomalyData?.summary?.detection_summary?.by_type || {}
  ).map((type) => normalizeValue(type));

  const anomalyTypeKeys = (anomalyData?.anomalies || [])
    .map((anomaly) => normalizeValue(anomaly.type))
    .filter(Boolean);

  const typeOptions = Array.from(new Set([...summaryTypeKeys, ...anomalyTypeKeys])).sort();

  const filteredAnomalies =
    anomalyData?.anomalies?.filter((anomaly) => {
      const anomalySeverity = normalizeValue(anomaly.severity);
      const anomalyType = normalizeValue(anomaly.type);
      if (selectedSeverity !== 'all' && anomalySeverity !== selectedSeverity) return false;
      if (selectedType !== 'all' && anomalyType !== selectedType) return false;
      return true;
    }) || [];

  if (loading) {
    return (
      <div className="flex items-center justify-center h-64">
        <ArrowPathIcon className="h-8 w-8 animate-spin" />
        <span className="ml-2">Loading anomaly data...</span>
      </div>
    );
  }

  if (error) {
    return (
      <div className="bg-red-50 border border-red-200 rounded-md p-4">
        <div className="flex">
          <ExclamationTriangleIcon className="h-5 w-5 text-red-400" />
          <div className="ml-3">
            <h3 className="text-sm font-medium text-red-800">Error</h3>
            <div className="mt-2 text-sm text-red-700">{error}</div>
          </div>
        </div>
      </div>
    );
  }

  if (!anomalyData) {
    return (
      <div className="bg-blue-50 border border-blue-200 rounded-md p-4">
        <div className="flex">
          <ExclamationTriangleIcon className="h-5 w-5 text-blue-400" />
          <div className="ml-3">
            <h3 className="text-sm font-medium text-blue-800">No Data</h3>
            <div className="mt-2 text-sm text-blue-700">No anomaly data available.</div>
          </div>
        </div>
      </div>
    );
  }

  const { anomalies, summary, detection_types } = anomalyData;
  const totalAnomalies = anomalies.length || 1;
  const criticalCount = anomalies.filter((a) => normalizeValue(a.severity) === 'critical').length;
  const highCount = anomalies.filter((a) => normalizeValue(a.severity) === 'high').length;

  return (
    <div className="space-y-6">
      {/* Header */}
      <div className="flex justify-between items-center">
        <div>
          <h1 className="text-3xl font-bold text-gray-900">Anomaly Detection Dashboard</h1>
          <p className="text-gray-600">Monitor and analyze supply chain anomalies</p>
        </div>
        <div className="flex space-x-2">
          {/* Notification Bell */}
          <div className="relative">
            <button
              onClick={() => setShowNotifications(!showNotifications)}
              className="p-2 border border-gray-300 rounded-md text-sm font-medium text-gray-700 bg-white hover:bg-gray-50 focus:outline-none focus:ring-2 focus:ring-offset-2 focus:ring-indigo-500 relative"
            >
              <BellIcon className="h-5 w-5" />
              {notifications.length > 0 && (
                <span className="absolute -top-1 -right-1 h-4 w-4 bg-red-500 text-white text-xs rounded-full flex items-center justify-center">
                  {notifications.length}
                </span>
              )}
            </button>

            {/* Notification Dropdown */}
            {showNotifications && (
              <div className="absolute right-0 mt-2 w-80 bg-white rounded-md shadow-lg border border-gray-200 z-50">
                <div className="py-1">
                  <div className="px-4 py-2 border-b border-gray-200">
                    <h3 className="text-sm font-medium text-gray-900">Notifications</h3>
                  </div>
                  {notifications.length === 0 ? (
                    <div className="px-4 py-3 text-sm text-gray-500">
                      No new notifications
                    </div>
                  ) : (
                    notifications.slice(0, 5).map((notification: any) => (
                      <div key={notification.id} className="px-4 py-3 border-b border-gray-100 last:border-b-0">
                        <div className="flex items-start justify-between">
                          <div className="flex-1">
                            <h4 className="text-sm font-medium text-gray-900">{notification.title}</h4>
                            <p className="text-xs text-gray-600 mt-1">{notification.message}</p>
                            <p className="text-xs text-gray-400 mt-1">
                              {new Date(notification.created_at).toLocaleString()}
                            </p>
                          </div>
                          <button
                            onClick={() => markNotificationAsRead(notification.id)}
                            className="ml-2 text-gray-400 hover:text-gray-600"
                          >
                            <CheckCircleIcon className="h-4 w-4" />
                          </button>
                        </div>
                      </div>
                    ))
                  )}
                </div>
              </div>
            )}
          </div>

          <button 
            className="px-4 py-2 border border-gray-300 rounded-md text-sm font-medium text-gray-700 bg-white hover:bg-gray-50 focus:outline-none focus:ring-2 focus:ring-offset-2 focus:ring-indigo-500"
            onClick={fetchAnomalyData}
          >
            <ArrowPathIcon className="h-4 w-4 mr-2 inline" />
            Refresh
          </button>
          <button className="px-4 py-2 border border-gray-300 rounded-md text-sm font-medium text-gray-700 bg-white hover:bg-gray-50 focus:outline-none focus:ring-2 focus:ring-offset-2 focus:ring-indigo-500">
            <ArrowDownTrayIcon className="h-4 w-4 mr-2 inline" />
            Export
          </button>
        </div>
      </div>

      {/* Summary Cards */}
      <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-4 gap-4">
        <div className="bg-white rounded-lg shadow p-6">
          <div className="flex items-center">
            <div className="flex-shrink-0">
              <ExclamationTriangleIcon className="h-6 w-6 text-gray-400" />
            </div>
            <div className="ml-5 w-0 flex-1">
              <dl>
                <dt className="text-sm font-medium text-gray-500 truncate">Total Anomalies</dt>
                <dd className="text-lg font-medium text-gray-900">{anomalies.length}</dd>
              </dl>
            </div>
          </div>
          <div className="mt-4">
            <div className="text-sm text-gray-500">Detected anomalies</div>
          </div>
        </div>

        <div className="bg-white rounded-lg shadow p-6">
          <div className="flex items-center">
            <div className="flex-shrink-0">
              <ExclamationTriangleIcon className="h-6 w-6 text-red-500" />
            </div>
            <div className="ml-5 w-0 flex-1">
              <dl>
                <dt className="text-sm font-medium text-gray-500 truncate">Critical Issues</dt>
                <dd className="text-lg font-medium text-red-600">{criticalCount}</dd>
              </dl>
            </div>
          </div>
          <div className="mt-4">
            <div className="text-sm text-gray-500">Require immediate attention</div>
          </div>
        </div>

        <div className="bg-white rounded-lg shadow p-6">
          <div className="flex items-center">
            <div className="flex-shrink-0">
              <ExclamationTriangleIcon className="h-6 w-6 text-orange-500" />
            </div>
            <div className="ml-5 w-0 flex-1">
              <dl>
                <dt className="text-sm font-medium text-gray-500 truncate">High Priority</dt>
                <dd className="text-lg font-medium text-orange-600">{highCount}</dd>
              </dl>
            </div>
          </div>
          <div className="mt-4">
            <div className="text-sm text-gray-500">High priority issues</div>
          </div>
        </div>

        <div className="bg-white rounded-lg shadow p-6">
          <div className="flex items-center">
            <div className="flex-shrink-0">
              <EyeIcon className="h-6 w-6 text-gray-400" />
            </div>
            <div className="ml-5 w-0 flex-1">
              <dl>
                <dt className="text-sm font-medium text-gray-500 truncate">Avg Confidence</dt>
                <dd className="text-lg font-medium text-gray-900">
                  {summary.statistics.average_confidence ? 
                    `${(summary.statistics.average_confidence * 100).toFixed(1)}%` : 
                    'N/A'
                  }
                </dd>
              </dl>
            </div>
          </div>
          <div className="mt-4">
            <div className="text-sm text-gray-500">Detection confidence</div>
          </div>
        </div>
      </div>

      {/* Detection Types */}
      <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-4 gap-4">
        <div className="bg-white rounded-lg shadow p-6">
          <div className="flex items-center">
            <div className="flex-shrink-0">
              <ArrowTrendingUpIcon className="h-6 w-6 text-gray-400" />
            </div>
            <div className="ml-5 w-0 flex-1">
              <dl>
                <dt className="text-sm font-medium text-gray-500 truncate">Demand Anomalies</dt>
                <dd className="text-lg font-medium text-gray-900">{detection_types.demand_anomalies}</dd>
              </dl>
            </div>
          </div>
          <div className="mt-4">
            <div className="w-full bg-gray-200 rounded-full h-2">
              <div 
                className="bg-indigo-600 h-2 rounded-full" 
                style={{ width: `${(detection_types.demand_anomalies / totalAnomalies) * 100}%` }}
              ></div>
            </div>
          </div>
        </div>

        <div className="bg-white rounded-lg shadow p-6">
          <div className="flex items-center">
            <div className="flex-shrink-0">
              <CubeIcon className="h-6 w-6 text-gray-400" />
            </div>
            <div className="ml-5 w-0 flex-1">
              <dl>
                <dt className="text-sm font-medium text-gray-500 truncate">Inventory Issues</dt>
                <dd className="text-lg font-medium text-gray-900">{detection_types.inventory_anomalies}</dd>
              </dl>
            </div>
          </div>
          <div className="mt-4">
            <div className="w-full bg-gray-200 rounded-full h-2">
              <div 
                className="bg-indigo-600 h-2 rounded-full" 
                style={{ width: `${(detection_types.inventory_anomalies / totalAnomalies) * 100}%` }}
              ></div>
            </div>
          </div>
        </div>

        <div className="bg-white rounded-lg shadow p-6">
          <div className="flex items-center">
            <div className="flex-shrink-0">
              <UserGroupIcon className="h-6 w-6 text-gray-400" />
            </div>
            <div className="ml-5 w-0 flex-1">
              <dl>
                <dt className="text-sm font-medium text-gray-500 truncate">Supplier Issues</dt>
                <dd className="text-lg font-medium text-gray-900">{detection_types.supplier_anomalies}</dd>
              </dl>
            </div>
          </div>
          <div className="mt-4">
            <div className="w-full bg-gray-200 rounded-full h-2">
              <div 
                className="bg-indigo-600 h-2 rounded-full" 
                style={{ width: `${(detection_types.supplier_anomalies / totalAnomalies) * 100}%` }}
              ></div>
            </div>
          </div>
        </div>

        <div className="bg-white rounded-lg shadow p-6">
          <div className="flex items-center">
            <div className="flex-shrink-0">
              <CurrencyDollarIcon className="h-6 w-6 text-gray-400" />
            </div>
            <div className="ml-5 w-0 flex-1">
              <dl>
                <dt className="text-sm font-medium text-gray-500 truncate">Price Anomalies</dt>
                <dd className="text-lg font-medium text-gray-900">{detection_types.price_anomalies}</dd>
              </dl>
            </div>
          </div>
          <div className="mt-4">
            <div className="w-full bg-gray-200 rounded-full h-2">
              <div 
                className="bg-indigo-600 h-2 rounded-full" 
                style={{ width: `${(detection_types.price_anomalies / totalAnomalies) * 100}%` }}
              ></div>
            </div>
          </div>
        </div>
      </div>

      {/* Main Content */}
      <div className="bg-white rounded-lg shadow">
        <div className="border-b border-gray-200">
          <nav className="-mb-px flex space-x-8 px-6" aria-label="Tabs">
            {['anomalies', 'insights', 'recommendations'].map((tab) => (
              <button
                key={tab}
                onClick={() => setActiveTab(tab)}
                className={`${
                  activeTab === tab
                    ? 'border-indigo-500 text-indigo-600'
                    : 'border-transparent text-gray-500 hover:text-gray-700 hover:border-gray-300'
                } whitespace-nowrap py-4 px-1 border-b-2 font-medium text-sm capitalize`}
              >
                {tab}
              </button>
            ))}
          </nav>
        </div>

        <div className="p-6">
          {activeTab === 'anomalies' && (
            <div className="space-y-4">
              {/* Filters */}
              <div className="flex space-x-4 mb-6 items-center">
                <select
                  value={selectedSeverity}
                  onChange={(e) => setSelectedSeverity(e.target.value)}
                  className="px-3 py-2 border border-gray-300 rounded-md text-sm focus:outline-none focus:ring-2 focus:ring-indigo-500"
                >
                  <option value="all">All Severities</option>
                  {severityOptions.map((severity) => (
                    <option key={severity} value={severity}>
                      {formatTypeLabel(severity)}
                    </option>
                  ))}
                </select>
                <select
                  value={selectedType}
                  onChange={(e) => setSelectedType(e.target.value)}
                  className="px-3 py-2 border border-gray-300 rounded-md text-sm focus:outline-none focus:ring-2 focus:ring-indigo-500"
                >
                  <option value="all">All Types</option>
                  {typeOptions.map((type) => (
                    <option key={type} value={type}>
                      {formatTypeLabel(type)}
                    </option>
                  ))}
                </select>
                <button
                  onClick={() => {
                    setSelectedSeverity('all');
                    setSelectedType('all');
                  }}
                  className="px-3 py-2 border border-gray-300 rounded-md text-sm font-medium text-gray-700 bg-white hover:bg-gray-50 focus:outline-none focus:ring-2 focus:ring-offset-2 focus:ring-indigo-500"
                >
                  Clear Filters
                </button>
                <span className="text-sm text-gray-500">
                  Showing {filteredAnomalies.length} of {anomalies.length} anomalies
                </span>
              </div>

              {/* Anomalies List */}
              <div className="grid grid-cols-1 lg:grid-cols-2 gap-4">
                {filteredAnomalies.map((anomaly) => (
                  <AnomalyCard 
                    key={anomaly.id} 
                    anomaly={anomaly}
                    onViewDetails={handleViewDetails}
                    onResolve={(anomalyId) => console.log('Resolve anomaly:', anomalyId)}
                  />
                ))}
              </div>
            </div>
          )}

          {activeTab === 'insights' && (
            <div className="space-y-4">
              <div>
                <h3 className="text-lg font-medium text-gray-900 mb-2">Summary</h3>
                <p className="text-sm text-gray-600">{summary.insights.summary}</p>
              </div>
              <div>
                <h3 className="text-lg font-medium text-gray-900 mb-2">Key Insights</h3>
                <ul className="space-y-2">
                  {summary.insights.key_insights.map((insight, index) => (
                    <li key={index} className="text-sm text-gray-600 flex items-start">
                      <CheckCircleIcon className="h-4 w-4 mr-2 mt-0.5 text-green-500 flex-shrink-0" />
                      {insight}
                    </li>
                  ))}
                </ul>
              </div>
            </div>
          )}

          {activeTab === 'recommendations' && (
            <div className="space-y-4">
              <h3 className="text-lg font-medium text-gray-900 mb-4">Recommendations</h3>
              <div className="space-y-3">
                {summary.insights.recommendations.map((recommendation, index) => (
                  <div key={index} className="bg-yellow-50 border border-yellow-200 rounded-md p-4">
                    <div className="flex">
                      <ExclamationTriangleIcon className="h-5 w-5 text-yellow-400" />
                      <div className="ml-3">
                        <h4 className="text-sm font-medium text-yellow-800">Recommendation {index + 1}</h4>
                        <div className="mt-2 text-sm text-yellow-700">{recommendation}</div>
                      </div>
                    </div>
                  </div>
                ))}
              </div>
            </div>
          )}
        </div>
      </div>
      
      {/* Anomaly Details Modal */}
      <AnomalyDetailsModal
        anomaly={selectedAnomaly}
        isOpen={isModalOpen}
        onClose={handleCloseModal}
      />
    </div>
  );
};

export default AnomalyDashboard;
