import React, { useState, useEffect } from 'react';
import { TrendingUp, Package, ShoppingCart, DollarSign, AlertTriangle, Bot, BarChart3, Sun, Moon } from 'lucide-react';
import CopilotChat from '../components/CopilotChat';
import { api } from '../lib/api';
import { useTheme } from '../store/themeStore';

// Simple reusable chart widgets using SVG for no external deps
const Sparkline: React.FC<{ points: number[]; color?: string }> = ({ points, color = '#0078D4' }) => {
  const width = 120;
  const height = 40;
  const max = Math.max(...points, 1);
  const path = points.map((p, i) => {
    const x = (i / (points.length - 1)) * width;
    const y = height - (p / max) * height;
    return `${i === 0 ? 'M' : 'L'}${x},${y}`;
  }).join(' ');
  return (
    <svg width={width} height={height} viewBox={`0 0 ${width} ${height}`} className="opacity-80">
      <defs>
        <linearGradient id="sparklineGradient" x1="0%" y1="0%" x2="0%" y2="100%">
          <stop offset="0%" stopColor={color} stopOpacity="0.3" />
          <stop offset="100%" stopColor={color} stopOpacity="0" />
        </linearGradient>
      </defs>
      <path d={path} fill="none" stroke={color} strokeWidth="2" strokeLinecap="round" strokeLinejoin="round" />
    </svg>
  );
};

const StatCard: React.FC<{ title: string; value: string; change: string; icon: React.ReactNode; trend?: number[]; color?: string }> = ({ title, value, change, icon, trend, color = '#0078D4' }) => {
  const isPositive = change.startsWith('+');
  
  return (
    <div className="card-hover group">
      <div className="flex items-start justify-between">
        <div className="flex-1">
          <p className="text-sm font-medium text-gray-500 dark:text-gray-400">{title}</p>
          <p className="text-2xl font-bold text-gray-900 dark:text-white mt-1">{value}</p>
          <p className={`text-sm font-medium mt-2 ${isPositive ? 'text-success-600 dark:text-success-400' : 'text-danger-600 dark:text-danger-400'}`}>
            {change} <span className="text-gray-400 dark:text-gray-500 font-normal">vs last period</span>
          </p>
        </div>
        <div className="flex items-center gap-4">
          <div 
            className="w-12 h-12 rounded-xl flex items-center justify-center transition-transform group-hover:scale-110"
            style={{ backgroundColor: `${color}15` }}
          >
            <span style={{ color }}>{icon}</span>
          </div>
        </div>
      </div>
      {trend && (
        <div className="mt-4 pt-4 border-t border-gray-100 dark:border-gray-700">
          <Sparkline points={trend} color={color} />
        </div>
      )}
    </div>
  );
};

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

  const { resolvedTheme, toggleTheme } = useTheme();
  
  return (
    <div className="p-6 lg:p-8 space-y-8">
      {/* Header Section */}
      <div className="flex flex-col sm:flex-row sm:items-center sm:justify-between gap-4">
        <div>
          <h1 className="text-3xl font-bold text-gray-900 dark:text-white">
            SupplyMind AI
          </h1>
          <p className="text-gray-500 dark:text-gray-400 mt-1">
            Welcome back! Here's your supply chain overview.
          </p>
        </div>
        <div className="flex items-center gap-3">
          <button 
            onClick={toggleTheme}
            className="btn-ghost p-2.5 rounded-xl"
            aria-label="Toggle theme"
          >
            {resolvedTheme === 'dark' ? (
              <Sun className="w-5 h-5 text-primary-500" />
            ) : (
              <Moon className="w-5 h-5 text-gray-600" />
            )}
          </button>
          <button className="btn-primary">
            <Bot className="w-4 h-4 mr-2" />
            AI Assistant
          </button>
          <button className="btn-secondary">
            <BarChart3 className="w-4 h-4 mr-2" />
            Reports
          </button>
        </div>
      </div>

      {/* Stats Grid */}
      <div className="grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-4 gap-6">
        {stats.map((s, index) => (
          <StatCard 
            key={s.title} 
            {...s} 
            color={['#0078D4', '#10b981', '#f59e0b', '#ef4444'][index]}
          />
        ))}
      </div>

      {/* AI Insights Section */}
      <div className="grid grid-cols-1 lg:grid-cols-2 gap-6">
        {/* Demand Forecast */}
        <div className="card">
          <div className="flex items-center justify-between mb-5">
            <h3 className="font-semibold text-gray-900 dark:text-white flex items-center gap-2">
              <Bot className="w-5 h-5 text-primary-500" />
              AI Demand Forecast
            </h3>
            <span className="badge-info">Live</span>
          </div>
          {forecasts.length > 0 ? (
            <div className="space-y-3">
              {forecasts.slice(0, 5).map((forecast: any, index: number) => (
                <div key={index} className="flex justify-between items-center p-3 bg-gray-50 dark:bg-gray-700/50 rounded-lg">
                  <span className="text-sm text-gray-600 dark:text-gray-300">{forecast.date}</span>
                  <div className="text-right">
                    <span className="font-semibold text-gray-900 dark:text-white">{forecast.predicted_demand}</span>
                    <span className="text-xs text-gray-500 dark:text-gray-400 ml-2">
                      ±{Math.round((forecast.confidence_interval.upper - forecast.confidence_interval.lower) / 2)}
                    </span>
                  </div>
                </div>
              ))}
            </div>
          ) : (
            <div className="text-center py-8">
              <div className="w-16 h-16 mx-auto mb-4 rounded-full bg-primary-100 dark:bg-primary-900/30 flex items-center justify-center">
                <Bot className="w-8 h-8 text-primary-500" />
              </div>
              <p className="text-gray-500 dark:text-gray-400">Loading AI forecasts...</p>
            </div>
          )}
        </div>

        {/* Risk Assessment */}
        <div className="card">
          <div className="flex items-center justify-between mb-5">
            <h3 className="font-semibold text-gray-900 dark:text-white flex items-center gap-2">
              <AlertTriangle className="w-5 h-5 text-warning-500" />
              Risk Assessment
            </h3>
            <span className="badge-warning">Monitoring</span>
          </div>
          {risks.length > 0 ? (
            <div className="space-y-3">
              {risks.slice(0, 5).map((risk: any, index: number) => (
                <div key={index} className="flex justify-between items-center p-3 bg-gray-50 dark:bg-gray-700/50 rounded-lg">
                  <span className="text-sm text-gray-600 dark:text-gray-300 truncate flex-1 mr-2">{risk.item_name}</span>
                  <span className={`px-2.5 py-1 text-xs font-medium rounded-full ${
                    risk.risk_level === 'critical' ? 'badge-danger' :
                    risk.risk_level === 'high' ? 'bg-orange-100 dark:bg-orange-900/30 text-orange-700 dark:text-orange-400' :
                    risk.risk_level === 'medium' ? 'badge-warning' :
                    'badge-success'
                  }`}>
                    {risk.risk_level}
                  </span>
                </div>
              ))}
            </div>
          ) : (
            <div className="text-center py-8">
              <div className="w-16 h-16 mx-auto mb-4 rounded-full bg-success-100 dark:bg-success-900/30 flex items-center justify-center">
                <AlertTriangle className="w-8 h-8 text-success-500" />
              </div>
              <p className="text-gray-500 dark:text-gray-400">Analyzing supply chain risks...</p>
            </div>
          )}
        </div>
      </div>

      {/* AI Copilot - Full Width Section */}
      <div className="card bg-gray-50 dark:bg-gray-800/50 border border-gray-200 dark:border-gray-700">
        <div className="flex items-center justify-between mb-5">
          <h3 className="font-semibold text-gray-900 dark:text-white flex items-center gap-2">
            <Bot className="w-5 h-5 text-primary-600 dark:text-primary-400" />
            AI Copilot
          </h3>
          <span className="badge-success">Online</span>
        </div>
        <p className="text-sm text-gray-600 dark:text-gray-300 mb-4">Ask about performance, risks, and recommendations.</p>
        <CopilotChat />
      </div>

      {/* Charts Section */}
      <div className="grid grid-cols-1 lg:grid-cols-2 gap-6">
        <div className="card">
          <div className="flex items-center justify-between mb-6">
            <h3 className="font-semibold text-gray-900 dark:text-white">Sales Trend</h3>
            <span className="text-sm text-success-600 dark:text-success-400 font-medium">+24%</span>
          </div>
          <Sparkline points={[10,12,9,14,16,18,17,20,24,22,26,30]} color="#10b981" />
        </div>
        <div className="card">
          <div className="flex items-center justify-between mb-6">
            <h3 className="font-semibold text-gray-900 dark:text-white">Inventory Turnover</h3>
            <span className="text-sm text-warning-600 dark:text-warning-400 font-medium">+8%</span>
          </div>
          <Sparkline points={[3,4,3,5,4,6,5,7,6,8]} color="#f59e0b" />
        </div>
      </div>

      {/* Alerts Section */}
      {apiData?.alerts && apiData.alerts.length > 0 && (
        <div className="card">
          <h3 className="font-semibold text-gray-900 dark:text-white mb-5">Active Alerts</h3>
          <div className="space-y-3">
            {apiData.alerts.map((alert: any, index: number) => (
              <div key={index} className={`p-4 rounded-xl ${
                alert.type === 'critical' ? 'bg-danger-50 dark:bg-danger-900/20 border border-danger-200 dark:border-danger-800' :
                alert.type === 'warning' ? 'bg-warning-50 dark:bg-warning-900/20 border border-warning-200 dark:border-warning-800' :
                'bg-primary-50 dark:bg-primary-900/20 border border-primary-200 dark:border-primary-800'
              }`}>
                <div className="flex items-center gap-3">
                  <span className="text-xl">
                    {alert.type === 'critical' ? '🚨' : 
                     alert.type === 'warning' ? '⚠️' : 'ℹ️'}
                  </span>
                  <p className={`text-sm font-medium ${
                    alert.type === 'critical' ? 'text-danger-700 dark:text-danger-300' :
                    alert.type === 'warning' ? 'text-warning-700 dark:text-warning-300' :
                    'text-primary-700 dark:text-primary-300'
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
