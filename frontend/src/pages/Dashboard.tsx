import React, { useState, useEffect } from 'react';
import { TrendingUp, Package, ShoppingCart, DollarSign, AlertTriangle, Bot, BarChart3 } from 'lucide-react';
import CopilotChat from '../components/CopilotChat';
import api from '../lib/api';

// Simple reusable chart widgets using SVG for no external deps
const Sparkline: React.FC<{ points: number[]; color?: string }> = ({ points, color = '#2563eb' }) => {
  const width = 120;
  const height = 40;
  const max = Math.max(...points, 1);
  const path = points.map((p, i) => {
    const x = (i / (points.length - 1)) * width;
    const y = height - (p / max) * height;
    return `${i === 0 ? 'M' : 'L'}${x},${y}`;
  }).join(' ');
  return (
    <svg width={width} height={height} viewBox={`0 0 ${width} ${height}`}>
      <path d={path} fill="none" stroke={color} strokeWidth="2" />
    </svg>
  );
};

const StatCard: React.FC<{ title: string; value: string; change: string; icon: React.ReactNode; trend?: number[] }> = ({ title, value, change, icon, trend }) => (
  <div className="bg-white rounded-lg border p-4 flex items-center justify-between gap-4">
    <div>
      <div className="text-sm text-gray-500">{title}</div>
      <div className="text-2xl font-semibold text-gray-900">{value}</div>
      <div className={`text-sm ${change.startsWith('+') ? 'text-green-600' : 'text-red-600'}`}>{change}</div>
    </div>
    <div className="flex items-center gap-4">
      <div className="p-2 rounded-full bg-blue-50 text-blue-600">{icon}</div>
      {trend && <Sparkline points={trend} />}
    </div>
  </div>
);

const Dashboard: React.FC = () => {
  const [apiData, setApiData] = useState<any>(null);
  const [forecasts, setForecasts] = useState<any[]>([]);
  const [risks, setRisks] = useState<any[]>([]);
  const [loading, setLoading] = useState(true);

  useEffect(() => {
    fetchDashboardData();
    fetchForecasts();
    fetchRisks();
  }, []);

  const fetchDashboardData = async () => {
    try {
      const data = await api.getDashboardData();
      setApiData(data);
    } catch (error) {
      console.error('Error fetching dashboard data:', error);
    }
  };

  const fetchForecasts = async () => {
    try {
      const data = await api.getForecasts();
      setForecasts(data.forecasts || []);
    } catch (error) {
      console.error('Error fetching forecasts:', error);
    }
  };

  const fetchRisks = async () => {
    try {
      const data = await api.getRiskAssessment();
      setRisks(data.risks || []);
    } catch (error) {
      console.error('Error fetching risks:', error);
    } finally {
      setLoading(false);
    }
  };

  // Use API data if available, otherwise use placeholder data
  const stats = apiData ? [
    { 
      title: 'Total Inventory', 
      value: apiData.kpi.total_inventory.toLocaleString(), 
      change: '+2.3%', 
      icon: <Package className="w-6 h-6" />, 
      trend: [15000, 15200, 15100, 15300, 15420] 
    },
    { 
      title: 'Active Orders', 
      value: apiData.kpi.active_orders.toString(), 
      change: '+5.2%', 
      icon: <ShoppingCart className="w-6 h-6" />, 
      trend: [200, 210, 220, 225, 234] 
    },
    { 
      title: 'Suppliers', 
      value: apiData.kpi.suppliers.toString(), 
      change: '+1.2%', 
      icon: <TrendingUp className="w-6 h-6" />, 
      trend: [42, 43, 44, 44, 45] 
    },
    { 
      title: 'Risk Score', 
      value: apiData.kpi.risk_score.toString(), 
      change: '-0.5%', 
      icon: <AlertTriangle className="w-6 h-6" />, 
      trend: [2.8, 2.7, 2.6, 2.5, 2.3] 
    },
  ] : [
    { title: 'Revenue', value: '$125,430', change: '+5.2%', icon: <DollarSign className="w-6 h-6" />, trend: [5,6,4,7,8,9,6,8] },
    { title: 'Orders', value: '1,240', change: '+2.1%', icon: <ShoppingCart className="w-6 h-6" />, trend: [12,10,14,13,15,16,18,20] },
    { title: 'Units in Stock', value: '18,930', change: '-0.8%', icon: <Package className="w-6 h-6" />, trend: [20,19,19,18,18,19,18,17] },
    { title: 'Growth', value: '3.1%', change: '+0.4%', icon: <TrendingUp className="w-6 h-6" />, trend: [1,2,1,3,2,3,4,3] },
  ];

  return (
    <div className="p-6 space-y-6">
      <div className="flex justify-between items-center">
        <h1 className="text-2xl font-bold text-gray-900">SupplyMind AI Dashboard</h1>
        <div className="flex gap-2">
          <button className="flex items-center gap-2 px-4 py-2 bg-blue-600 text-white rounded-lg hover:bg-blue-700">
            <Bot className="w-4 h-4" />
            AI Assistant
          </button>
          <button className="flex items-center gap-2 px-4 py-2 border border-gray-300 rounded-lg hover:bg-gray-50">
            <BarChart3 className="w-4 h-4" />
            Reports
          </button>
        </div>
      </div>

      {/* Stats Grid */}
      <div className="grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-4 gap-4">
        {stats.map((s) => (
          <StatCard key={s.title} {...s} />
        ))}
      </div>

      {/* AI Insights Section */}
      <div className="grid grid-cols-1 lg:grid-cols-3 gap-6">
        {/* Demand Forecast */}
        <div className="bg-white rounded-lg border p-4">
          <h3 className="font-semibold text-gray-900 mb-4 flex items-center gap-2">
            <Bot className="w-5 h-5 text-blue-600" />
            AI Demand Forecast
          </h3>
          {forecasts.length > 0 ? (
            <div className="space-y-3">
              {forecasts.slice(0, 5).map((forecast: any, index: number) => (
                <div key={index} className="flex justify-between items-center p-2 bg-gray-50 rounded">
                  <span className="text-sm text-gray-600">{forecast.date}</span>
                  <div className="text-right">
                    <span className="font-medium">{forecast.predicted_demand}</span>
                    <span className="text-xs text-gray-500 ml-2">
                      ±{Math.round((forecast.confidence_interval.upper - forecast.confidence_interval.lower) / 2)}
                    </span>
                  </div>
                </div>
              ))}
            </div>
          ) : (
            <div className="text-center py-8 text-gray-500">
              <div className="text-3xl mb-2">📊</div>
              <p className="text-sm">Loading AI forecasts...</p>
            </div>
          )}
        </div>

        {/* Risk Assessment */}
        <div className="bg-white rounded-lg border p-4">
          <h3 className="font-semibold text-gray-900 mb-4 flex items-center gap-2">
            <AlertTriangle className="w-5 h-5 text-orange-600" />
            Risk Assessment
          </h3>
          {risks.length > 0 ? (
            <div className="space-y-3">
              {risks.slice(0, 5).map((risk: any, index: number) => (
                <div key={index} className="flex justify-between items-center p-2 bg-gray-50 rounded">
                  <span className="text-sm text-gray-600 truncate">{risk.item_name}</span>
                  <span className={`px-2 py-1 text-xs font-medium rounded-full ${
                    risk.risk_level === 'critical' ? 'bg-red-100 text-red-800' :
                    risk.risk_level === 'high' ? 'bg-orange-100 text-orange-800' :
                    risk.risk_level === 'medium' ? 'bg-yellow-100 text-yellow-800' :
                    'bg-green-100 text-green-800'
                  }`}>
                    {risk.risk_level}
                  </span>
                </div>
              ))}
            </div>
          ) : (
            <div className="text-center py-8 text-gray-500">
              <div className="text-3xl mb-2">🛡️</div>
              <p className="text-sm">Analyzing supply chain risks...</p>
            </div>
          )}
        </div>

        {/* Copilot Chat */}
        <div className="bg-white rounded-lg border p-4">
          <h3 className="font-semibold text-gray-900 mb-4 flex items-center gap-2">
            <Bot className="w-5 h-5 text-purple-600" />
            AI Copilot
          </h3>
          <p className="text-sm text-gray-500 mb-3">Ask about performance, risks, and recommendations.</p>
          <CopilotChat />
        </div>
      </div>

      {/* Charts Section */}
      <div className="grid grid-cols-1 lg:grid-cols-2 gap-6">
        <div className="bg-white rounded-lg border p-4">
          <h2 className="font-semibold text-gray-900 mb-4">Sales Trend</h2>
          <Sparkline points={[10,12,9,14,16,18,17,20,24,22,26,30]} color="#10b981" />
        </div>
        <div className="bg-white rounded-lg border p-4">
          <h2 className="font-semibold text-gray-900 mb-4">Inventory Turnover</h2>
          <Sparkline points={[3,4,3,5,4,6,5,7,6,8]} color="#f59e0b" />
        </div>
      </div>

      {/* Alerts Section */}
      {apiData?.alerts && (
        <div className="bg-white rounded-lg border p-4">
          <h3 className="font-semibold text-gray-900 mb-4">Active Alerts</h3>
          <div className="space-y-3">
            {apiData.alerts.map((alert: any, index: number) => (
              <div key={index} className={`p-3 rounded-lg ${
                alert.type === 'critical' ? 'bg-red-50 border border-red-200' :
                alert.type === 'warning' ? 'bg-yellow-50 border border-yellow-200' :
                'bg-blue-50 border border-blue-200'
              }`}>
                <div className="flex items-center gap-3">
                  <span className="text-xl">
                    {alert.type === 'critical' ? '🚨' : 
                     alert.type === 'warning' ? '⚠️' : 'ℹ️'}
                  </span>
                  <p className={`text-sm font-medium ${
                    alert.type === 'critical' ? 'text-red-800' :
                    alert.type === 'warning' ? 'text-yellow-800' :
                    'text-blue-800'
                  }`}>
                    {alert.message}
                  </p>
                </div>
              </div>
            ))}
          </div>
        </div>
      )}
    </div>
  );
};

export default Dashboard;
