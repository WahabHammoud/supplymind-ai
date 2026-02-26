import React, { useState, useEffect } from 'react';
import { riskService } from '../../services/riskService';
import { SupplierKPI } from '../../types';
import { ArrowTrendingUpIcon, ArrowTrendingDownIcon } from '@heroicons/react/24/outline';

const SupplierKPIs: React.FC = () => {
  const [kpis, setKpis] = useState<SupplierKPI[]>([]);
  const [loading, setLoading] = useState(true);

  useEffect(() => {
    fetchKPIs();
  }, []);

  const fetchKPIs = async () => {
    try {
      const data = await riskService.getSupplierKPIs();
      // Handle paginated response
      const kpisArray = Array.isArray(data) ? data : data.results || [];
      setKpis(kpisArray);
    } catch (error) {
      console.error('Error fetching KPIs:', error);
    } finally {
      setLoading(false);
    }
  };

  const getTrendIcon = (trend?: string) => {
    if (!trend) return null;
    return trend.includes('up') ? (
      <ArrowTrendingUpIcon className="h-4 w-4 text-green-500" />
    ) : (
      <ArrowTrendingDownIcon className="h-4 w-4 text-red-500" />
    );
  };

  if (loading) {
    return (
      <div className="flex items-center justify-center h-64">
        <div className="text-lg text-gray-600">Loading supplier KPIs...</div>
      </div>
    );
  }

  return (
    <div>
      <div className="mb-8">
        <h1 className="text-2xl font-bold text-gray-900">Supplier KPIs</h1>
        <p className="text-gray-600">Monitor supplier performance metrics</p>
      </div>

      {/* KPI Cards */}
      <div className="grid grid-cols-1 gap-6 lg:grid-cols-2 xl:grid-cols-3 mb-8">
        {kpis.slice(0, 6).map((kpi) => (
          <div key={kpi.id} className="card">
            <div className="flex items-center justify-between mb-4">
              <h3 className="text-lg font-medium text-gray-900">{kpi.kpi_type}</h3>
              {getTrendIcon(kpi.trend)}
            </div>
            <div className="space-y-2">
              <div className="flex items-baseline">
                <span className="text-3xl font-bold text-gray-900">{kpi.value}</span>
                <span className="ml-2 text-sm text-gray-500">{kpi.unit}</span>
              </div>
              {kpi.target_value && (
                <div className="flex items-center justify-between text-sm">
                  <span className="text-gray-600">Target: {kpi.target_value}{kpi.unit}</span>
                  <span className={`font-medium ${
                    kpi.performance_ratio && kpi.performance_ratio >= 1 
                      ? 'text-green-600' 
                      : 'text-red-600'
                  }`}>
                    {kpi.performance_ratio ? `${(kpi.performance_ratio * 100).toFixed(1)}%` : 'N/A'}
                  </span>
                </div>
              )}
              <div className="text-xs text-gray-500">
                Period: {kpi.period_start} to {kpi.period_end}
              </div>
            </div>
          </div>
        ))}
      </div>

      {/* KPI Table */}
      <div className="card">
        <h3 className="text-lg font-medium text-gray-900 mb-4">All Supplier KPIs</h3>
        <div className="overflow-x-auto">
          <table className="min-w-full divide-y divide-gray-200">
            <thead className="bg-gray-50">
              <tr>
                <th className="px-6 py-3 text-left text-xs font-medium text-gray-500 uppercase tracking-wider">
                  Supplier ID
                </th>
                <th className="px-6 py-3 text-left text-xs font-medium text-gray-500 uppercase tracking-wider">
                  KPI Type
                </th>
                <th className="px-6 py-3 text-left text-xs font-medium text-gray-500 uppercase tracking-wider">
                  Value
                </th>
                <th className="px-6 py-3 text-left text-xs font-medium text-gray-500 uppercase tracking-wider">
                  Target
                </th>
                <th className="px-6 py-3 text-left text-xs font-medium text-gray-500 uppercase tracking-wider">
                  Performance
                </th>
                <th className="px-6 py-3 text-left text-xs font-medium text-gray-500 uppercase tracking-wider">
                  Period
                </th>
              </tr>
            </thead>
            <tbody className="bg-white divide-y divide-gray-200">
              {kpis.map((kpi) => (
                <tr key={kpi.id}>
                  <td className="px-6 py-4 whitespace-nowrap text-sm text-gray-900">
                    {kpi.supplier_id}
                  </td>
                  <td className="px-6 py-4 whitespace-nowrap text-sm text-gray-500">
                    {kpi.kpi_type}
                  </td>
                  <td className="px-6 py-4 whitespace-nowrap text-sm text-gray-500">
                    {kpi.value}{kpi.unit}
                  </td>
                  <td className="px-6 py-4 whitespace-nowrap text-sm text-gray-500">
                    {kpi.target_value ? `${kpi.target_value}${kpi.unit}` : 'N/A'}
                  </td>
                  <td className="px-6 py-4 whitespace-nowrap">
                    <span className={`px-2 inline-flex text-xs leading-5 font-semibold rounded-full ${
                      kpi.performance_ratio && kpi.performance_ratio >= 1 
                        ? 'bg-green-100 text-green-800' 
                        : 'bg-red-100 text-red-800'
                    }`}>
                      {kpi.performance_ratio ? `${(kpi.performance_ratio * 100).toFixed(1)}%` : 'N/A'}
                    </span>
                  </td>
                  <td className="px-6 py-4 whitespace-nowrap text-sm text-gray-500">
                    {kpi.period_start} - {kpi.period_end}
                  </td>
                </tr>
              ))}
            </tbody>
          </table>
        </div>
      </div>
    </div>
  );
};

export default SupplierKPIs;
