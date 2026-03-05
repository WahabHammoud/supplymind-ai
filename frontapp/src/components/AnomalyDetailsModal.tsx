import React from 'react';
import {
  XMarkIcon,
  ExclamationTriangleIcon,
  ArrowTrendingUpIcon,
  CubeIcon,
  UserGroupIcon,
  CurrencyDollarIcon,
  ClockIcon,
  ChartBarIcon,
} from '@heroicons/react/24/outline';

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
  entity_id?: string;
  entity_type?: string;
  priority_rank?: number;
  priority_score?: number;
}

interface AnomalyDetailsModalProps {
  anomaly: Anomaly | null;
  isOpen: boolean;
  onClose: () => void;
}

const AnomalyDetailsModal: React.FC<AnomalyDetailsModalProps> = ({ 
  anomaly, 
  isOpen, 
  onClose 
}) => {
  if (!isOpen || !anomaly) return null;

  const getSeverityColor = (severity: string) => {
    switch (severity) {
      case 'critical': return 'text-red-600 bg-red-50 border-red-200';
      case 'high': return 'text-orange-600 bg-orange-50 border-orange-200';
      case 'medium': return 'text-yellow-600 bg-yellow-50 border-yellow-200';
      case 'low': return 'text-green-600 bg-green-50 border-green-200';
      default: return 'text-gray-600 bg-gray-50 border-gray-200';
    }
  };

  const getTypeIcon = (type: string) => {
    switch (type) {
      case 'demand_anomaly':
      case 'demand_spike':
      case 'demand_drop':
        return <ArrowTrendingUpIcon className="h-5 w-5" />;
      case 'inventory_anomaly':
      case 'stockout_risk':
      case 'overstock':
      case 'obsolescence_risk':
        return <CubeIcon className="h-5 w-5" />;
      case 'supplier_anomaly':
      case 'performance_issue':
      case 'financial_risk':
        return <UserGroupIcon className="h-5 w-5" />;
      case 'price_anomaly':
      case 'price_spike':
      case 'price_drop':
        return <CurrencyDollarIcon className="h-5 w-5" />;
      default:
        return <ExclamationTriangleIcon className="h-5 w-5" />;
    }
  };

  const formatValue = (value?: number | null) => {
    if (value === undefined || value === null) return 'N/A';
    if (typeof value !== 'number') return 'N/A';
    if (value >= 1000000) return `${(value / 1000000).toFixed(1)}M`;
    if (value >= 1000) return `${(value / 1000).toFixed(1)}K`;
    return value.toFixed(2);
  };

  const formatDate = (dateString: string) => {
    return new Date(dateString).toLocaleString();
  };

  const sourceId =
    anomaly.entity_id ||
    anomaly.metadata?.entity_id ||
    anomaly.metadata?.supplier_id ||
    anomaly.metadata?.item_id ||
    anomaly.metadata?.shipment_id;
  const sourceType =
    anomaly.entity_type ||
    anomaly.metadata?.entity_type ||
    (anomaly.metadata?.supplier_id ? 'supplier' : undefined) ||
    (anomaly.metadata?.item_id ? 'item' : undefined) ||
    (anomaly.metadata?.shipment_id ? 'shipment' : undefined);

  return (
    <div className="fixed inset-0 bg-black bg-opacity-50 flex items-center justify-center z-50">
      <div className="bg-white rounded-lg shadow-xl max-w-2xl w-full mx-4 max-h-[90vh] overflow-y-auto">
        {/* Header */}
        <div className="border-b border-gray-200 px-6 py-4 flex items-center justify-between">
          <div className="flex items-center space-x-3">
            {getTypeIcon(anomaly.type)}
            <h2 className="text-xl font-semibold text-gray-900">Anomaly Details</h2>
          </div>
          <button
            onClick={onClose}
            className="text-gray-400 hover:text-gray-500 focus:outline-none"
          >
            <XMarkIcon className="h-6 w-6" />
          </button>
        </div>

        {/* Content */}
        <div className="px-6 py-4 space-y-6">
          {/* Basic Information */}
          <div className="grid grid-cols-1 md:grid-cols-2 gap-4">
            <div>
              <h3 className="text-sm font-medium text-gray-500 mb-2">Type</h3>
              <div className="flex items-center space-x-2">
                {getTypeIcon(anomaly.type)}
                <span className="text-sm font-medium text-gray-900">
                  {anomaly.type.replace('_', ' ').replace(/\b\w/g, l => l.toUpperCase())}
                </span>
              </div>
            </div>
            
            <div>
              <h3 className="text-sm font-medium text-gray-500 mb-2">Severity</h3>
              <span className={`inline-flex items-center px-3 py-1 rounded-full text-xs font-medium border ${getSeverityColor(anomaly.severity)}`}>
                {anomaly.severity.toUpperCase()}
              </span>
            </div>

            <div>
              <h3 className="text-sm font-medium text-gray-500 mb-2">Confidence</h3>
              <div className="flex items-center space-x-2">
                <ChartBarIcon className="h-4 w-4 text-gray-400" />
                <span className="text-sm text-gray-900">
                  {anomaly.confidence ? `${(anomaly.confidence * 100).toFixed(1)}%` : 'N/A'}
                </span>
              </div>
            </div>

            <div>
              <h3 className="text-sm font-medium text-gray-500 mb-2">Detected</h3>
              <div className="flex items-center space-x-2">
                <ClockIcon className="h-4 w-4 text-gray-400" />
                <span className="text-sm text-gray-900">{formatDate(anomaly.date)}</span>
              </div>
            </div>
          </div>

          {/* Description */}
          <div>
            <h3 className="text-sm font-medium text-gray-500 mb-2">Description</h3>
            <p className="text-sm text-gray-700 leading-relaxed">{anomaly.description}</p>
          </div>

          {/* Risk Source */}
          {sourceId && (
            <div>
              <h3 className="text-sm font-medium text-gray-500 mb-2">Risk Source</h3>
              <div className="bg-indigo-50 rounded-md p-3 border border-indigo-100">
                <div className="text-xs text-indigo-700">Entity ID</div>
                <div className="text-sm font-semibold text-indigo-900 break-all">{String(sourceId)}</div>
                {sourceType && (
                  <div className="text-xs text-indigo-700 mt-1">Entity Type: {String(sourceType)}</div>
                )}
              </div>
            </div>
          )}

          {/* Detection Method */}
          <div>
            <h3 className="text-sm font-medium text-gray-500 mb-2">Detection Method</h3>
            <div className="bg-gray-50 rounded-md p-3">
              <code className="text-sm text-gray-700">{anomaly.method}</code>
            </div>
          </div>

          {/* Values */}
          {(anomaly.value !== undefined || anomaly.threshold !== undefined) && (
            <div>
              <h3 className="text-sm font-medium text-gray-500 mb-2">Values</h3>
              <div className="grid grid-cols-1 md:grid-cols-2 gap-4">
                {anomaly.value !== undefined && (
                  <div className="bg-gray-50 rounded-md p-3">
                    <div className="text-xs text-gray-500 mb-1">Current Value</div>
                    <div className="text-lg font-semibold text-gray-900">
                      {formatValue(anomaly.value)}
                    </div>
                  </div>
                )}
                {anomaly.threshold !== undefined && (
                  <div className="bg-gray-50 rounded-md p-3">
                    <div className="text-xs text-gray-500 mb-1">Threshold</div>
                    <div className="text-lg font-semibold text-gray-900">
                      {formatValue(anomaly.threshold)}
                    </div>
                  </div>
                )}
              </div>
            </div>
          )}

          {/* Priority Information */}
          {(anomaly.priority_rank !== undefined || anomaly.priority_score !== undefined) && (
            <div>
              <h3 className="text-sm font-medium text-gray-500 mb-2">Priority Information</h3>
              <div className="grid grid-cols-1 md:grid-cols-2 gap-4">
                {anomaly.priority_rank !== undefined && (
                  <div className="bg-blue-50 rounded-md p-3">
                    <div className="text-xs text-blue-500 mb-1">Priority Rank</div>
                    <div className="text-lg font-semibold text-blue-900">
                      #{anomaly.priority_rank}
                    </div>
                  </div>
                )}
                {anomaly.priority_score !== undefined && (
                  <div className="bg-blue-50 rounded-md p-3">
                    <div className="text-xs text-blue-500 mb-1">Priority Score</div>
                    <div className="text-lg font-semibold text-blue-900">
                      {anomaly.priority_score.toFixed(1)}
                    </div>
                  </div>
                )}
              </div>
            </div>
          )}

          {/* Metadata */}
          {anomaly.metadata && Object.keys(anomaly.metadata).length > 0 && (
            <div>
              <h3 className="text-sm font-medium text-gray-500 mb-2">Additional Information</h3>
              <div className="bg-gray-50 rounded-md p-4">
                <div className="grid grid-cols-1 md:grid-cols-2 gap-3">
                  {Object.entries(anomaly.metadata).map(([key, value]) => (
                    <div key={key} className="flex justify-between items-start">
                      <span className="text-xs text-gray-500 capitalize">
                        {key.replace('_', ' ')}:
                      </span>
                      <span className="text-xs font-medium text-gray-900 text-right ml-2">
                        {typeof value === 'number' ? formatValue(value) : String(value)}
                      </span>
                    </div>
                  ))}
                </div>
              </div>
            </div>
          )}

          {/* Actions */}
          <div className="flex space-x-3 pt-4 border-t border-gray-200">
            <button
              onClick={onClose}
              className="flex-1 px-4 py-2 border border-gray-300 rounded-md text-sm font-medium text-gray-700 bg-white hover:bg-gray-50 focus:outline-none focus:ring-2 focus:ring-offset-2 focus:ring-indigo-500"
            >
              Close
            </button>
            <button
              onClick={() => {
                if (anomaly) {
                  const exportData = {
                    anomaly: anomaly,
                    exported_at: new Date().toISOString(),
                    export_format: 'json'
                  };
                  const blob = new Blob([JSON.stringify(exportData, null, 2)], { type: 'application/json' });
                  const url = URL.createObjectURL(blob);
                  const link = document.createElement('a');
                  link.href = url;
                  link.download = `anomaly-${anomaly.id}-${new Date().toISOString().split('T')[0]}.json`;
                  document.body.appendChild(link);
                  link.click();
                  document.body.removeChild(link);
                  URL.revokeObjectURL(url);
                }
              }}
              className="flex-1 px-4 py-2 border border-transparent rounded-md text-sm font-medium text-white bg-indigo-600 hover:bg-indigo-700 focus:outline-none focus:ring-2 focus:ring-offset-2 focus:ring-indigo-500"
            >
              Export Details
            </button>
          </div>
        </div>
      </div>
    </div>
  );
};

export default AnomalyDetailsModal;
