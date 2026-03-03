import React from 'react';
import {
  ExclamationTriangleIcon,
  ArrowTrendingUpIcon,
  CubeIcon,
  UserGroupIcon,
  CurrencyDollarIcon,
  EyeIcon,
  ClockIcon,
  CheckCircleIcon,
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

interface AnomalyCardProps {
  anomaly: Anomaly;
  onViewDetails?: (anomaly: Anomaly) => void;
  onResolve?: (anomalyId: string) => void;
}

const AnomalyCard: React.FC<AnomalyCardProps> = ({ 
  anomaly, 
  onViewDetails, 
  onResolve 
}) => {
  const getSeverityColor = (severity: string) => {
    switch (severity) {
      case 'critical': return 'bg-red-500 text-white';
      case 'high': return 'bg-orange-500 text-white';
      case 'medium': return 'bg-yellow-500 text-black';
      case 'low': return 'bg-blue-500 text-white';
      default: return 'bg-gray-500 text-white';
    }
  };

  const getSeverityIcon = (severity: string) => {
    return <ExclamationTriangleIcon className="h-4 w-4" />;
  };

  const getTypeIcon = (type: string) => {
    switch (type) {
      case 'demand_anomaly': return <ArrowTrendingUpIcon className="h-4 w-4" />;
      case 'inventory_anomaly': return <CubeIcon className="h-4 w-4" />;
      case 'supplier_anomaly': return <UserGroupIcon className="h-4 w-4" />;
      case 'price_anomaly': return <CurrencyDollarIcon className="h-4 w-4" />;
      default: return <ExclamationTriangleIcon className="h-4 w-4" />;
    }
  };

  const getTypeLabel = (type: string) => {
    switch (type) {
      case 'demand_anomaly': return 'Demand';
      case 'inventory_anomaly': return 'Inventory';
      case 'supplier_anomaly': return 'Supplier';
      case 'price_anomaly': return 'Price';
      default: return type.replace('_', ' ').replace(/\b\w/g, l => l.toUpperCase());
    }
  };

  const getConfidenceColor = (confidence?: number | null) => {
    if (!confidence) return 'text-gray-500';
    if (confidence >= 0.8) return 'text-green-600';
    if (confidence >= 0.6) return 'text-yellow-600';
    return 'text-red-600';
  };

  const formatValue = (value?: number | null) => {
    if (value === undefined || value === null) return 'N/A';
    if (typeof value !== 'number') return 'N/A';
    if (value >= 1000000) return `${(value / 1000000).toFixed(1)}M`;
    if (value >= 1000) return `${(value / 1000).toFixed(1)}K`;
    return value.toFixed(2);
  };

  const getRiskSource = () => {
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
    return {
      sourceId: sourceId ? String(sourceId) : '',
      sourceType: sourceType ? String(sourceType) : '',
    };
  };
  const { sourceId, sourceType } = getRiskSource();

  return (
    <div className="bg-white rounded-lg shadow-md hover:shadow-lg transition-shadow duration-200 p-4">
      <div className="flex justify-between items-start mb-3">
        <div className="flex items-center space-x-2">
          {getTypeIcon(anomaly.type)}
          <div>
            <h3 className="text-lg font-semibold">{getTypeLabel(anomaly.type)}</h3>
            <p className="text-xs text-gray-500">
              Detected: {anomaly.method}
            </p>
          </div>
        </div>
        <div className="flex flex-col items-end space-y-1">
          <span className={`inline-flex items-center px-2 py-1 rounded-full text-xs font-medium ${getSeverityColor(anomaly.severity)}`}>
            {getSeverityIcon(anomaly.severity)}
            <span className="ml-1">{anomaly.severity.toUpperCase()}</span>
          </span>
          <div className={`text-xs font-medium ${getConfidenceColor(anomaly.confidence)}`}>
            {anomaly.confidence ? `${(anomaly.confidence * 100).toFixed(1)}% confidence` : 'N/A confidence'}
          </div>
        </div>
      </div>
      
      <div className="space-y-3">
        <p className="text-sm text-gray-700 leading-relaxed">
          {anomaly.description}
        </p>

        {sourceId && (
          <div className="bg-indigo-50 border border-indigo-100 rounded-md px-3 py-2">
            <div className="text-xs text-indigo-700 font-medium">Risk Source ID</div>
            <div className="text-sm font-semibold text-indigo-900 break-all">{sourceId}</div>
            {sourceType && (
              <div className="text-xs text-indigo-700">Type: {sourceType}</div>
            )}
          </div>
        )}
        
        {/* Metadata Display */}
        <div className="grid grid-cols-2 gap-2 text-xs">
          <div className="flex items-center space-x-1">
            <ClockIcon className="h-3 w-3 text-gray-500" />
            <span className="text-gray-600">{anomaly.date}</span>
          </div>
          
          {anomaly.priority_rank && (
            <div className="flex items-center space-x-1">
              <CheckCircleIcon className="h-3 w-3 text-gray-500" />
              <span className="text-gray-600">Priority: #{anomaly.priority_rank}</span>
            </div>
          )}
          
          {anomaly.value !== undefined && (
            <div className="flex items-center space-x-1">
              <span className="text-gray-500">Value:</span>
              <span className="font-medium">{formatValue(anomaly.value)}</span>
            </div>
          )}
          
          {anomaly.threshold !== undefined && (
            <div className="flex items-center space-x-1">
              <span className="text-gray-500">Threshold:</span>
              <span className="font-medium">{formatValue(anomaly.threshold)}</span>
            </div>
          )}
        </div>

        {/* Additional Metadata */}
        {Object.keys(anomaly.metadata).length > 0 && (
          <div className="border-t pt-2">
            <div className="text-xs text-gray-500 mb-1">Additional Details:</div>
            <div className="grid grid-cols-2 gap-1 text-xs">
              {Object.entries(anomaly.metadata).slice(0, 4).map(([key, value]) => (
                <div key={key} className="flex justify-between">
                  <span className="text-gray-600 capitalize">{key.replace('_', ' ')}:</span>
                  <span className="font-medium truncate ml-1">
                    {typeof value === 'number' ? formatValue(value) : String(value)}
                  </span>
                </div>
              ))}
            </div>
          </div>
        )}

        {/* Action Buttons */}
        <div className="flex space-x-2 pt-2">
          <button 
            className="flex-1 px-3 py-2 border border-gray-300 rounded-md text-sm font-medium text-gray-700 bg-white hover:bg-gray-50 focus:outline-none focus:ring-2 focus:ring-offset-2 focus:ring-indigo-500"
            onClick={() => onViewDetails?.(anomaly)}
          >
            <EyeIcon className="h-3 w-3 mr-1 inline" />
            Details
          </button>
          {onResolve && (
            <button 
              className="flex-1 px-3 py-2 border border-transparent rounded-md text-sm font-medium text-white bg-indigo-600 hover:bg-indigo-700 focus:outline-none focus:ring-2 focus:ring-offset-2 focus:ring-indigo-500"
              onClick={() => onResolve(anomaly.id)}
            >
              Resolve
            </button>
          )}
        </div>
      </div>
    </div>
  );
};

export default AnomalyCard;
