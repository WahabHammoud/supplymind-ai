import React, { useState, useEffect } from 'react';
import { riskService } from '../../services/riskService';
import { AnomalyDetection } from '../../types';
import { ExclamationTriangleIcon, EyeIcon } from '@heroicons/react/24/outline';

const Anomalies: React.FC = () => {
  const [anomalies, setAnomalies] = useState<AnomalyDetection[]>([]);
  const [criticalAnomalies, setCriticalAnomalies] = useState<AnomalyDetection[]>([]);
  const [loading, setLoading] = useState(true);
  const [selectedAnomaly, setSelectedAnomaly] = useState<AnomalyDetection | null>(null);

  useEffect(() => {
    fetchAnomalies();
  }, []);

  const fetchAnomalies = async () => {
    try {
      const [allAnomalies, critical] = await Promise.all([
        riskService.getAnomalies(),
        riskService.getCriticalAnomalies(),
      ]);
      
      // Handle paginated response for allAnomalies only
      const anomaliesArray = Array.isArray(allAnomalies) ? allAnomalies : allAnomalies.results || [];
      
      setAnomalies(anomaliesArray);
      setCriticalAnomalies(critical);
    } catch (error) {
      console.error('Error fetching anomalies:', error);
    } finally {
      setLoading(false);
    }
  };

  const getConfidenceColor = (level: string) => {
    switch (level) {
      case 'VERY_HIGH': return 'bg-red-100 text-red-800';
      case 'HIGH': return 'bg-orange-100 text-orange-800';
      case 'MEDIUM': return 'bg-yellow-100 text-yellow-800';
      case 'LOW': return 'bg-green-100 text-green-800';
      default: return 'bg-gray-100 text-gray-800';
    }
  };

  if (loading) {
    return (
      <div className="flex items-center justify-center h-64">
        <div className="text-lg text-gray-600">Loading anomalies...</div>
      </div>
    );
  }

  return (
    <div>
      <div className="mb-8">
        <h1 className="text-2xl font-bold text-gray-900">Anomaly Detection</h1>
        <p className="text-gray-600">AI-powered anomaly detection in your supply chain</p>
      </div>

      {/* Critical Anomalies Alert */}
      {criticalAnomalies.length > 0 && (
        <div className="card mb-8 border-l-4 border-red-500 bg-red-50">
          <div className="flex items-center">
            <ExclamationTriangleIcon className="h-6 w-6 text-red-500 mr-3" />
            <div>
              <h3 className="text-lg font-medium text-red-900">Critical Anomalies Detected</h3>
              <p className="text-red-700">{criticalAnomalies.length} critical anomalies require immediate investigation.</p>
            </div>
          </div>
        </div>
      )}

      {/* Stats Cards */}
      <div className="grid grid-cols-1 gap-5 sm:grid-cols-2 lg:grid-cols-4 mb-8">
        <div className="card">
          <div className="flex items-center">
            <div className="flex-shrink-0 p-3 rounded-lg bg-blue-500">
              <ExclamationTriangleIcon className="h-6 w-6 text-white" />
            </div>
            <div className="ml-4">
              <p className="text-sm font-medium text-gray-600">Total Anomalies</p>
              <p className="text-2xl font-semibold text-gray-900">{anomalies.length}</p>
            </div>
          </div>
        </div>

        <div className="card">
          <div className="flex items-center">
            <div className="flex-shrink-0 p-3 rounded-lg bg-red-500">
              <ExclamationTriangleIcon className="h-6 w-6 text-white" />
            </div>
            <div className="ml-4">
              <p className="text-sm font-medium text-gray-600">Critical</p>
              <p className="text-2xl font-semibold text-gray-900">{criticalAnomalies.length}</p>
            </div>
          </div>
        </div>

        <div className="card">
          <div className="flex items-center">
            <div className="flex-shrink-0 p-3 rounded-lg bg-yellow-500">
              <ExclamationTriangleIcon className="h-6 w-6 text-white" />
            </div>
            <div className="ml-4">
              <p className="text-sm font-medium text-gray-600">Under Investigation</p>
              <p className="text-2xl font-semibold text-gray-900">
                {anomalies.filter(a => a.is_investigated).length}
              </p>
            </div>
          </div>
        </div>

        <div className="card">
          <div className="flex items-center">
            <div className="flex-shrink-0 p-3 rounded-lg bg-green-500">
              <ExclamationTriangleIcon className="h-6 w-6 text-white" />
            </div>
            <div className="ml-4">
              <p className="text-sm font-medium text-gray-600">False Positives</p>
              <p className="text-2xl font-semibold text-gray-900">
                {anomalies.filter(a => a.is_false_positive).length}
              </p>
            </div>
          </div>
        </div>
      </div>

      {/* Anomalies Table */}
      <div className="card">
        <h3 className="text-lg font-medium text-gray-900 mb-4">Recent Anomalies</h3>
        <div className="overflow-x-auto">
          <table className="min-w-full divide-y divide-gray-200">
            <thead className="bg-gray-50">
              <tr>
                <th className="px-6 py-3 text-left text-xs font-medium text-gray-500 uppercase tracking-wider">
                  Type
                </th>
                <th className="px-6 py-3 text-left text-xs font-medium text-gray-500 uppercase tracking-wider">
                  Entity
                </th>
                <th className="px-6 py-3 text-left text-xs font-medium text-gray-500 uppercase tracking-wider">
                  Feature
                </th>
                <th className="px-6 py-3 text-left text-xs font-medium text-gray-500 uppercase tracking-wider">
                  Confidence
                </th>
                <th className="px-6 py-3 text-left text-xs font-medium text-gray-500 uppercase tracking-wider">
                  Deviation
                </th>
                <th className="px-6 py-3 text-left text-xs font-medium text-gray-500 uppercase tracking-wider">
                  Status
                </th>
                <th className="px-6 py-3 text-left text-xs font-medium text-gray-500 uppercase tracking-wider">
                  Actions
                </th>
              </tr>
            </thead>
            <tbody className="bg-white divide-y divide-gray-200">
              {anomalies.slice(0, 10).map((anomaly) => (
                <tr key={anomaly.id}>
                  <td className="px-6 py-4 whitespace-nowrap text-sm text-gray-900">
                    {anomaly.anomaly_type}
                  </td>
                  <td className="px-6 py-4 whitespace-nowrap text-sm text-gray-500">
                    {anomaly.entity_type} - {anomaly.entity_id}
                  </td>
                  <td className="px-6 py-4 whitespace-nowrap text-sm text-gray-500">
                    {anomaly.feature_name}
                  </td>
                  <td className="px-6 py-4 whitespace-nowrap">
                    <span className={`px-2 inline-flex text-xs leading-5 font-semibold rounded-full ${getConfidenceColor(anomaly.confidence_level)}`}>
                      {anomaly.confidence_level}
                    </span>
                  </td>
                  <td className="px-6 py-4 whitespace-nowrap text-sm text-gray-500">
                    {anomaly.deviation_percentage.toFixed(1)}%
                  </td>
                  <td className="px-6 py-4 whitespace-nowrap">
                    <span className={`px-2 inline-flex text-xs leading-5 font-semibold rounded-full ${
                      anomaly.is_investigated 
                        ? 'bg-yellow-100 text-yellow-800' 
                        : 'bg-gray-100 text-gray-800'
                    }`}>
                      {anomaly.is_investigated ? 'Investigated' : 'Pending'}
                    </span>
                  </td>
                  <td className="px-6 py-4 whitespace-nowrap text-sm font-medium">
                    <button
                      onClick={() => setSelectedAnomaly(anomaly)}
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

      {/* Anomaly Details Modal */}
      {selectedAnomaly && (
        <div className="fixed inset-0 bg-gray-600 bg-opacity-50 overflow-y-auto h-full w-full z-50">
          <div className="relative top-20 mx-auto p-5 border w-96 shadow-lg rounded-md bg-white">
            <h3 className="text-lg font-bold text-gray-900 mb-4">Anomaly Details</h3>
            <div className="space-y-3">
              <div>
                <span className="font-medium">Type:</span> {selectedAnomaly.anomaly_type}
              </div>
              <div>
                <span className="font-medium">Entity:</span> {selectedAnomaly.entity_type} - {selectedAnomaly.entity_id}
              </div>
              <div>
                <span className="font-medium">Feature:</span> {selectedAnomaly.feature_name}
              </div>
              <div>
                <span className="font-medium">Confidence:</span> 
                <span className={`ml-2 px-2 inline-flex text-xs leading-5 font-semibold rounded-full ${getConfidenceColor(selectedAnomaly.confidence_level)}`}>
                  {selectedAnomaly.confidence_level}
                </span>
              </div>
              <div>
                <span className="font-medium">Actual Value:</span> {selectedAnomaly.actual_value}
              </div>
              <div>
                <span className="font-medium">Expected Value:</span> {selectedAnomaly.expected_value}
              </div>
              <div>
                <span className="font-medium">Deviation:</span> {selectedAnomaly.deviation_percentage.toFixed(1)}%
              </div>
              <div>
                <span className="font-medium">Period:</span> {selectedAnomaly.period_start} to {selectedAnomaly.period_end}
              </div>
              <div>
                <span className="font-medium">Status:</span> {selectedAnomaly.is_investigated ? 'Investigated' : 'Pending Investigation'}
              </div>
              {selectedAnomaly.investigation_notes && (
                <div>
                  <span className="font-medium">Investigation Notes:</span> {selectedAnomaly.investigation_notes}
                </div>
              )}
            </div>
            <div className="flex justify-end mt-6">
              <button
                onClick={() => setSelectedAnomaly(null)}
                className="btn btn-secondary"
              >
                Close
              </button>
            </div>
          </div>
        </div>
      )}
    </div>
  );
};

export default Anomalies;
