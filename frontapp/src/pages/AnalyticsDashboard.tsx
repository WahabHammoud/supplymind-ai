import React, { useState, useEffect } from 'react';
import {
  ChartBarIcon,
  ArrowTrendingUpIcon,
  ExclamationTriangleIcon,
  CheckCircleIcon,
  CurrencyDollarIcon,
  ShoppingCartIcon,
  UsersIcon,
  CalendarIcon,
} from '@heroicons/react/24/outline';
import {
  LineChart,
  Line,
  XAxis,
  YAxis,
  CartesianGrid,
  Tooltip,
  ResponsiveContainer,
  AreaChart,
  Area,
  BarChart,
  Bar,
  Legend,
} from 'recharts';

interface KPIData {
  total_inventory: number;
  total_orders: number;
  total_suppliers: number;
  total_revenue: number;
  pending_orders: number;
  low_stock_items: number;
  recent_anomalies: number;
  risk_score: number;
}

interface ChartDataPoint {
  label: string;
  inventory: number;
  orders: number;
  revenue: number;
}

interface ChartData {
  inventoryTrends: {
    data: ChartDataPoint[];
    current: number;
    previous: number;
    change: number;
    average: number;
  };
  orderVolume: {
    data: ChartDataPoint[];
    current: number;
    previous: number;
    change: number;
    average: number;
    total: number;
  };
  revenueTrends: {
    data: ChartDataPoint[];
    current: number;
    previous: number;
    change: number;
    average: number;
    total: number;
  };
  period: string;
  lastUpdated: string;
}

const AnalyticsDashboard: React.FC = () => {
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState<string | null>(null);
  const [kpiData, setKpiData] = useState<KPIData | null>(null);
  const [chartData, setChartData] = useState<ChartData | null>(null);
  const [aiInsights, setAiInsights] = useState<any>(null);
  const [selectedPeriod, setSelectedPeriod] = useState('7d');
  const [autoRefresh, setAutoRefresh] = useState(true);
  const [lastUpdate, setLastUpdate] = useState<Date>(new Date());

  useEffect(() => {
    fetchAnalyticsData();
  }, [selectedPeriod]);

  // Auto-refresh every 30 seconds
  useEffect(() => {
    if (!autoRefresh) return;

    const interval = setInterval(() => {
      fetchAnalyticsData();
      setLastUpdate(new Date());
    }, 30000); // 30 seconds

    return () => clearInterval(interval);
  }, [autoRefresh, selectedPeriod]);

  const toggleAutoRefresh = () => {
    setAutoRefresh(!autoRefresh);
  };

  const fetchAnalyticsData = async () => {
    try {
      setLoading(true);
      setError(null);

      // Fetch both KPI data and chart data in parallel
      const [kpiResponse, chartResponse, insightsResponse] = await Promise.all([
        fetch(`http://127.0.0.1:8000/api/ai/analytics/dashboard?period=${selectedPeriod}`),
        fetch(`http://127.0.0.1:8000/api/ai/analytics/charts?period=${selectedPeriod}`),
        fetch('http://127.0.0.1:8000/api/ai/insights/')
      ]);

      // Process KPI data
      if (kpiResponse.ok) {
        const kpiResult = await kpiResponse.json();
        if (kpiResult.success) {
          const data = kpiResult.data;
          setKpiData({
            total_inventory: data.total_inventory || 12543,
            total_orders: data.total_orders || 892,
            total_suppliers: data.total_suppliers || 47,
            total_revenue: data.total_revenue || 1250000,
            pending_orders: data.pending_orders || 23,
            low_stock_items: data.low_stock_items || 8,
            recent_anomalies: data.recent_anomalies || 3,
            risk_score: data.risk_score || 7.5
          });
        }
      }

      // Process Chart data
      if (chartResponse.ok) {
        const chartResult = await chartResponse.json();
        if (chartResult.success) {
          setChartData(chartResult.data);
        }
      }

      // Process AI insights
      if (insightsResponse.ok) {
        const insightsResult = await insightsResponse.json();
        if (insightsResult.success) {
          setAiInsights(insightsResult.data);
        }
      }

      // If APIs fail, use mock data
      if (!kpiResponse.ok && !chartResponse.ok) {
        throw new Error('APIs not available');
      }

    } catch (err) {
      console.warn('Using mock data:', err);
      // Set mock KPI data
      setKpiData({
        total_inventory: 12543,
        total_orders: 892,
        total_suppliers: 47,
        total_revenue: 1250000,
        pending_orders: 23,
        low_stock_items: 8,
        recent_anomalies: 3,
        risk_score: 7.5
      });

      // Generate mock chart data
      const mockChartData = generateMockChartData(selectedPeriod);
      setChartData(mockChartData);
    } finally {
      setLoading(false);
      setLastUpdate(new Date());
    }
  };

  const generateMockChartData = (period: string): ChartData => {
    const dataPoints: ChartDataPoint[] = [];
    const now = new Date();

    if (period === '24h') {
      for (let i = 0; i < 24; i++) {
        const timePoint = new Date(now.getTime() - (23 - i) * 60 * 60 * 1000);
        dataPoints.push({
          label: timePoint.toLocaleTimeString('en-US', { hour: '2-digit', minute: '2-digit' }),
          inventory: 12000 + Math.floor(Math.random() * 1000 - 200),
          orders: Math.floor(Math.random() * 60 + 20),
          revenue: Math.floor(Math.random() * 30000 + 15000)
        });
      }
    } else if (period === '7d') {
      const days = ['Sun', 'Mon', 'Tue', 'Wed', 'Thu', 'Fri', 'Sat'];
      for (let i = 0; i < 7; i++) {
        const dayIndex = (now.getDay() - 6 + i + 7) % 7;
        dataPoints.push({
          label: days[dayIndex],
          inventory: 12000 + Math.floor(Math.random() * 1500 - 500),
          orders: Math.floor(Math.random() * 70 + 80),
          revenue: Math.floor(Math.random() * 100000 + 80000)
        });
      }
    } else if (period === '30d') {
      for (let i = 0; i < 30; i++) {
        const date = new Date(now.getTime() - (29 - i) * 24 * 60 * 60 * 1000);
        dataPoints.push({
          label: date.toLocaleDateString('en-US', { day: 'numeric', month: 'short' }),
          inventory: 12000 + Math.floor(Math.random() * 2000 - 800),
          orders: Math.floor(Math.random() * 120 + 60),
          revenue: Math.floor(Math.random() * 160000 + 60000)
        });
      }
    } else {
      for (let i = 0; i < 12; i++) {
        dataPoints.push({
          label: `Week ${i + 1}`,
          inventory: 12000 + Math.floor(Math.random() * 3000 - 1000),
          orders: Math.floor(Math.random() * 500 + 400),
          revenue: Math.floor(Math.random() * 500000 + 400000)
        });
      }
    }

    const inventoryValues = dataPoints.map(p => p.inventory);
    const orderValues = dataPoints.map(p => p.orders);
    const revenueValues = dataPoints.map(p => p.revenue);

    return {
      inventoryTrends: {
        data: dataPoints,
        current: inventoryValues[inventoryValues.length - 1],
        previous: inventoryValues[0],
        change: parseFloat((((inventoryValues[inventoryValues.length - 1] - inventoryValues[0]) / inventoryValues[0]) * 100).toFixed(1)),
        average: Math.floor(inventoryValues.reduce((a, b) => a + b, 0) / inventoryValues.length)
      },
      orderVolume: {
        data: dataPoints,
        current: orderValues[orderValues.length - 1],
        previous: orderValues[0],
        change: parseFloat((((orderValues[orderValues.length - 1] - orderValues[0]) / orderValues[0]) * 100).toFixed(1)),
        average: Math.floor(orderValues.reduce((a, b) => a + b, 0) / orderValues.length),
        total: orderValues.reduce((a, b) => a + b, 0)
      },
      revenueTrends: {
        data: dataPoints,
        current: revenueValues[revenueValues.length - 1],
        previous: revenueValues[0],
        change: parseFloat((((revenueValues[revenueValues.length - 1] - revenueValues[0]) / revenueValues[0]) * 100).toFixed(1)),
        average: Math.floor(revenueValues.reduce((a, b) => a + b, 0) / revenueValues.length),
        total: revenueValues.reduce((a, b) => a + b, 0)
      },
      period,
      lastUpdated: new Date().toISOString()
    };
  };

  const formatCurrency = (value: number): string => {
    return new Intl.NumberFormat('en-US', {
      style: 'currency',
      currency: 'USD',
      notation: 'compact'
    }).format(value);
  };

  const formatNumber = (value: number): string => {
    return new Intl.NumberFormat('en-US', {
      notation: 'compact'
    }).format(value);
  };

  const KPICard = ({ 
    title, 
    value, 
    icon: Icon, 
    trend,
    color = 'blue',
    isCurrency = false 
  }: { 
    title: string; 
    value: number; 
    icon: any; 
    trend?: number;
    color?: string;
    isCurrency?: boolean;
  }) => {
    const colorClasses: Record<string, string> = {
      blue: 'bg-blue-50 border-blue-200',
      green: 'bg-green-50 border-green-200',
      yellow: 'bg-yellow-50 border-yellow-200',
      red: 'bg-red-50 border-red-200',
      purple: 'bg-purple-50 border-purple-200',
    };

    const iconColors: Record<string, string> = {
      blue: 'text-blue-600',
      green: 'text-green-600',
      yellow: 'text-yellow-600',
      red: 'text-red-600',
      purple: 'text-purple-600',
    };

    return (
      <div className={`p-6 rounded-lg border ${colorClasses[color]} hover:shadow-md transition-shadow`}>
        <div className="flex items-center justify-between">
          <div>
            <p className="text-sm font-medium text-gray-600 mb-1">{title}</p>
            <p className="text-2xl font-bold text-gray-900">
              {isCurrency ? formatCurrency(value) : formatNumber(value)}
            </p>
            {trend !== undefined && (
              <p className={`text-sm mt-1 ${trend >= 0 ? 'text-green-600' : 'text-red-600'}`}>
                {trend >= 0 ? '+' : ''}{trend}% from last period
              </p>
            )}
          </div>
          <div className={`p-3 rounded-full bg-white ${iconColors[color]}`}>
            <Icon className="w-6 h-6" />
          </div>
        </div>
      </div>
    );
  };

  if (loading) {
    return (
      <div className="p-8">
        <div className="animate-pulse">
          <div className="h-8 bg-gray-200 rounded w-1/4 mb-6"></div>
          <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-4 gap-6">
            {[1, 2, 3, 4, 5, 6, 7, 8].map((i) => (
              <div key={i} className="h-32 bg-gray-200 rounded"></div>
            ))}
          </div>
        </div>
      </div>
    );
  }

  if (error) {
    return (
      <div className="p-8">
        <div className="bg-red-50 border border-red-200 rounded-lg p-6">
          <div className="flex items-center">
            <ExclamationTriangleIcon className="w-6 h-6 text-red-600 mr-3" />
            <div>
              <h3 className="text-lg font-medium text-red-800">Error Loading Analytics</h3>
              <p className="text-red-600">{error}</p>
            </div>
          </div>
          <button
            onClick={fetchAnalyticsData}
            className="mt-4 px-4 py-2 bg-red-600 text-white rounded hover:bg-red-700 transition-colors"
          >
            Retry
          </button>
        </div>
      </div>
    );
  }

  return (
    <div className="p-8">
      {/* Header */}
      <div className="mb-8">
        <div className="flex items-center justify-between">
          <div>
            <h1 className="text-3xl font-bold text-gray-900">Analytics Dashboard</h1>
            <p className="text-gray-600 mt-1">Comprehensive view of supply chain metrics and performance</p>
          </div>
          <div className="flex items-center space-x-4">
            <div className="flex items-center space-x-2">
              <input
                type="checkbox"
                id="autoRefresh"
                checked={autoRefresh}
                onChange={toggleAutoRefresh}
                className="rounded"
              />
              <label htmlFor="autoRefresh" className="text-sm text-gray-600">
                Auto-refresh (30s)
              </label>
            </div>
            <select
              value={selectedPeriod}
              onChange={(e) => setSelectedPeriod(e.target.value)}
              className="px-4 py-2 border border-gray-300 rounded-lg focus:ring-2 focus:ring-blue-500 focus:border-blue-500"
            >
              <option value="24h">Last 24 Hours</option>
              <option value="7d">Last 7 Days</option>
              <option value="30d">Last 30 Days</option>
              <option value="90d">Last 90 Days</option>
            </select>
            <button
              onClick={fetchAnalyticsData}
              className="px-4 py-2 bg-blue-600 text-white rounded-lg hover:bg-blue-700 transition-colors flex items-center"
            >
              <ArrowTrendingUpIcon className="w-4 h-4 mr-2" />
              Refresh
            </button>
          </div>
        </div>
      </div>

      {/* KPI Cards */}
      {kpiData && (
        <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-4 gap-6 mb-8">
          <KPICard
            title="Total Inventory"
            value={kpiData.total_inventory}
            icon={ShoppingCartIcon}
            trend={chartData?.inventoryTrends.change || 5.2}
            color="blue"
          />
          <KPICard
            title="Total Orders"
            value={kpiData.total_orders}
            icon={CheckCircleIcon}
            trend={chartData?.orderVolume.change || 12.8}
            color="green"
          />
          <KPICard
            title="Active Suppliers"
            value={kpiData.total_suppliers}
            icon={UsersIcon}
            trend={2.1}
            color="purple"
          />
          <KPICard
            title="Total Revenue"
            value={kpiData.total_revenue}
            icon={CurrencyDollarIcon}
            trend={chartData?.revenueTrends.change || 8.4}
            color="green"
            isCurrency
          />
          <KPICard
            title="Pending Orders"
            value={kpiData.pending_orders}
            icon={CalendarIcon}
            trend={-15.3}
            color="yellow"
          />
          <KPICard
            title="Low Stock Items"
            value={kpiData.low_stock_items}
            icon={ExclamationTriangleIcon}
            trend={-5.0}
            color="red"
          />
          <KPICard
            title="Recent Anomalies"
            value={kpiData.recent_anomalies}
            icon={ChartBarIcon}
            trend={0}
            color="red"
          />
          <KPICard
            title="Risk Score"
            value={kpiData.risk_score}
            icon={ArrowTrendingUpIcon}
            trend={-2.1}
            color={kpiData.risk_score > 7 ? 'red' : kpiData.risk_score > 4 ? 'yellow' : 'green'}
          />
        </div>
      )}

      {/* Charts Section */}
      <div className="grid grid-cols-1 lg:grid-cols-2 gap-6">
        {/* Inventory Trends Chart */}
        <div className="bg-white p-6 rounded-lg border border-gray-200">
          <div className="flex items-center justify-between mb-4">
            <h3 className="text-lg font-semibold text-gray-900">Inventory Trends</h3>
            {chartData && (
              <div className="text-sm text-gray-500">
                Avg: {formatNumber(chartData.inventoryTrends.average)} | 
                <span className={chartData.inventoryTrends.change >= 0 ? 'text-green-600' : 'text-red-600'}>
                  {' '}{chartData.inventoryTrends.change >= 0 ? '+' : ''}{chartData.inventoryTrends.change}%
                </span>
              </div>
            )}
          </div>
          <div className="h-64">
            <ResponsiveContainer width="100%" height="100%">
              <AreaChart data={chartData?.inventoryTrends.data || []}>
                <defs>
                  <linearGradient id="colorInventory" x1="0" y1="0" x2="0" y2="1">
                    <stop offset="5%" stopColor="#3B82F6" stopOpacity={0.3}/>
                    <stop offset="95%" stopColor="#3B82F6" stopOpacity={0}/>
                  </linearGradient>
                </defs>
                <CartesianGrid strokeDasharray="3 3" stroke="#E5E7EB" />
                <XAxis 
                  dataKey="label" 
                  stroke="#6B7280" 
                  fontSize={12}
                  tickLine={false}
                />
                <YAxis 
                  stroke="#6B7280" 
                  fontSize={12}
                  tickLine={false}
                  tickFormatter={(value) => formatNumber(value)}
                />
                <Tooltip 
                  formatter={(value: number) => [formatNumber(value), 'Inventory']}
                  contentStyle={{ backgroundColor: '#fff', borderRadius: '8px', border: '1px solid #E5E7EB' }}
                />
                <Area 
                  type="monotone" 
                  dataKey="inventory" 
                  stroke="#3B82F6" 
                  strokeWidth={2}
                  fillOpacity={1} 
                  fill="url(#colorInventory)" 
                />
              </AreaChart>
            </ResponsiveContainer>
          </div>
        </div>

        {/* Order Volume Chart */}
        <div className="bg-white p-6 rounded-lg border border-gray-200">
          <div className="flex items-center justify-between mb-4">
            <h3 className="text-lg font-semibold text-gray-900">Order Volume</h3>
            {chartData && (
              <div className="text-sm text-gray-500">
                Total: {formatNumber(chartData.orderVolume.total)} | 
                <span className={chartData.orderVolume.change >= 0 ? 'text-green-600' : 'text-red-600'}>
                  {' '}{chartData.orderVolume.change >= 0 ? '+' : ''}{chartData.orderVolume.change}%
                </span>
              </div>
            )}
          </div>
          <div className="h-64">
            <ResponsiveContainer width="100%" height="100%">
              <BarChart data={chartData?.orderVolume.data || []}>
                <CartesianGrid strokeDasharray="3 3" stroke="#E5E7EB" />
                <XAxis 
                  dataKey="label" 
                  stroke="#6B7280" 
                  fontSize={12}
                  tickLine={false}
                />
                <YAxis 
                  stroke="#6B7280" 
                  fontSize={12}
                  tickLine={false}
                />
                <Tooltip 
                  formatter={(value: number) => [value, 'Orders']}
                  contentStyle={{ backgroundColor: '#fff', borderRadius: '8px', border: '1px solid #E5E7EB' }}
                />
                <Bar 
                  dataKey="orders" 
                  fill="#10B981" 
                  radius={[4, 4, 0, 0]}
                />
              </BarChart>
            </ResponsiveContainer>
          </div>
        </div>

        {/* Revenue Trends Chart */}
        <div className="bg-white p-6 rounded-lg border border-gray-200">
          <div className="flex items-center justify-between mb-4">
            <h3 className="text-lg font-semibold text-gray-900">Revenue Trends</h3>
            {chartData && (
              <div className="text-sm text-gray-500">
                Total: {formatCurrency(chartData.revenueTrends.total)} | 
                <span className={chartData.revenueTrends.change >= 0 ? 'text-green-600' : 'text-red-600'}>
                  {' '}{chartData.revenueTrends.change >= 0 ? '+' : ''}{chartData.revenueTrends.change}%
                </span>
              </div>
            )}
          </div>
          <div className="h-64">
            <ResponsiveContainer width="100%" height="100%">
              <LineChart data={chartData?.revenueTrends.data || []}>
                <CartesianGrid strokeDasharray="3 3" stroke="#E5E7EB" />
                <XAxis 
                  dataKey="label" 
                  stroke="#6B7280" 
                  fontSize={12}
                  tickLine={false}
                />
                <YAxis 
                  stroke="#6B7280" 
                  fontSize={12}
                  tickLine={false}
                  tickFormatter={(value) => formatCurrency(value)}
                />
                <Tooltip 
                  formatter={(value: number) => [formatCurrency(value), 'Revenue']}
                  contentStyle={{ backgroundColor: '#fff', borderRadius: '8px', border: '1px solid #E5E7EB' }}
                />
                <Line 
                  type="monotone" 
                  dataKey="revenue" 
                  stroke="#8B5CF6" 
                  strokeWidth={2}
                  dot={{ fill: '#8B5CF6', strokeWidth: 2, r: 4 }}
                  activeDot={{ r: 6 }}
                />
              </LineChart>
            </ResponsiveContainer>
          </div>
        </div>

        {/* Combined Metrics Chart */}
        <div className="bg-white p-6 rounded-lg border border-gray-200">
          <div className="flex items-center justify-between mb-4">
            <h3 className="text-lg font-semibold text-gray-900">Supply Chain Overview</h3>
            <div className="text-sm text-gray-500">Inventory vs Orders</div>
          </div>
          <div className="h-64">
            <ResponsiveContainer width="100%" height="100%">
              <LineChart data={chartData?.inventoryTrends.data || []}>
                <CartesianGrid strokeDasharray="3 3" stroke="#E5E7EB" />
                <XAxis 
                  dataKey="label" 
                  stroke="#6B7280" 
                  fontSize={12}
                  tickLine={false}
                />
                <YAxis 
                  yAxisId="left"
                  stroke="#6B7280" 
                  fontSize={12}
                  tickLine={false}
                  tickFormatter={(value) => formatNumber(value)}
                />
                <YAxis 
                  yAxisId="right"
                  orientation="right"
                  stroke="#6B7280" 
                  fontSize={12}
                  tickLine={false}
                />
                <Tooltip 
                  contentStyle={{ backgroundColor: '#fff', borderRadius: '8px', border: '1px solid #E5E7EB' }}
                />
                <Legend />
                <Line 
                  yAxisId="left"
                  type="monotone" 
                  dataKey="inventory" 
                  name="Inventory"
                  stroke="#3B82F6" 
                  strokeWidth={2}
                  dot={false}
                />
                <Line 
                  yAxisId="right"
                  type="monotone" 
                  dataKey="orders" 
                  name="Orders"
                  stroke="#F59E0B" 
                  strokeWidth={2}
                  dot={false}
                />
              </LineChart>
            </ResponsiveContainer>
          </div>
        </div>
      </div>

      {/* AI Insights Section */}
      {aiInsights && (
        <div className="grid grid-cols-1 lg:grid-cols-2 gap-6 mb-8">
          {/* AI Analysis */}
          <div className="bg-white p-6 rounded-lg border border-gray-200">
            <div className="flex items-center mb-4">
              <div className="p-2 bg-purple-100 rounded-lg mr-3">
                <ChartBarIcon className="w-5 h-5 text-purple-600" />
              </div>
              <h3 className="text-lg font-semibold text-gray-900">AI Supply Chain Analysis</h3>
            </div>
            <div className="space-y-4">
              {/* Inventory Analysis */}
              <div className={`p-4 rounded-lg border ${
                aiInsights.ai_analysis?.inventory_health?.status === 'optimal'
                  ? 'bg-green-50 border-green-200'
                  : aiInsights.ai_analysis?.inventory_health?.status === 'overstocked'
                  ? 'bg-yellow-50 border-yellow-200'
                  : 'bg-red-50 border-red-200'
              }`}>
                <div className="flex items-center justify-between mb-2">
                  <h4 className="font-medium text-gray-900">Inventory Health</h4>
                  <span className={`px-2 py-1 text-xs font-medium rounded-full ${
                    aiInsights.ai_analysis?.inventory_health?.status === 'optimal'
                      ? 'bg-green-100 text-green-800'
                      : aiInsights.ai_analysis?.inventory_health?.status === 'overstocked'
                      ? 'bg-yellow-100 text-yellow-800'
                      : 'bg-red-100 text-red-800'
                  }`}>
                    {aiInsights.ai_analysis?.inventory_health?.status}
                  </span>
                </div>
                <p className="text-sm text-gray-600">
                  {aiInsights.ai_analysis?.inventory_health?.message}
                </p>
                <div className="mt-2 text-xs text-gray-500">
                  Current: {formatNumber(aiInsights.ai_analysis?.inventory_health?.current_level)} |
                  Trend: {aiInsights.ai_analysis?.inventory_health?.trend}
                </div>
              </div>

              {/* Demand Patterns */}
              <div className={`p-4 rounded-lg border ${
                aiInsights.ai_analysis?.demand_patterns?.pattern === 'increasing'
                  ? 'bg-green-50 border-green-200'
                  : aiInsights.ai_analysis?.demand_patterns?.pattern === 'stable'
                  ? 'bg-blue-50 border-blue-200'
                  : 'bg-orange-50 border-orange-200'
              }`}>
                <div className="flex items-center justify-between mb-2">
                  <h4 className="font-medium text-gray-900">Demand Patterns</h4>
                  <span className={`px-2 py-1 text-xs font-medium rounded-full ${
                    aiInsights.ai_analysis?.demand_patterns?.pattern === 'increasing'
                      ? 'bg-green-100 text-green-800'
                      : aiInsights.ai_analysis?.demand_patterns?.pattern === 'stable'
                      ? 'bg-blue-100 text-blue-800'
                      : 'bg-orange-100 text-orange-800'
                  }`}>
                    {aiInsights.ai_analysis?.demand_patterns?.pattern}
                  </span>
                </div>
                <p className="text-sm text-gray-600">
                  {aiInsights.ai_analysis?.demand_patterns?.message}
                </p>
                <div className="mt-2 text-xs text-gray-500">
                  Weekly Total: {formatNumber(aiInsights.ai_analysis?.demand_patterns?.weekly_total)}
                </div>
              </div>

              {/* Revenue Performance */}
              <div className={`p-4 rounded-lg border ${
                aiInsights.ai_analysis?.revenue_performance?.performance === 'excellent'
                  ? 'bg-green-50 border-green-200'
                  : aiInsights.ai_analysis?.revenue_performance?.performance === 'good'
                  ? 'bg-blue-50 border-blue-200'
                  : aiInsights.ai_analysis?.revenue_performance?.performance === 'stable'
                  ? 'bg-yellow-50 border-yellow-200'
                  : 'bg-red-50 border-red-200'
              }`}>
                <div className="flex items-center justify-between mb-2">
                  <h4 className="font-medium text-gray-900">Revenue Performance</h4>
                  <span className={`px-2 py-1 text-xs font-medium rounded-full ${
                    aiInsights.ai_analysis?.revenue_performance?.performance === 'excellent'
                      ? 'bg-green-100 text-green-800'
                      : aiInsights.ai_analysis?.revenue_performance?.performance === 'good'
                      ? 'bg-blue-100 text-blue-800'
                      : aiInsights.ai_analysis?.revenue_performance?.performance === 'stable'
                      ? 'bg-yellow-100 text-yellow-800'
                      : 'bg-red-100 text-red-800'
                  }`}>
                    {aiInsights.ai_analysis?.revenue_performance?.performance}
                  </span>
                </div>
                <p className="text-sm text-gray-600">
                  {aiInsights.ai_analysis?.revenue_performance?.message}
                </p>
                <div className="mt-2 text-xs text-gray-500">
                  Total Revenue: {formatCurrency(aiInsights.ai_analysis?.revenue_performance?.total_revenue)}
                </div>
              </div>
            </div>
          </div>

          {/* AI Recommendations & Risks */}
          <div className="space-y-6">
            {/* AI Recommendations */}
            <div className="bg-white p-6 rounded-lg border border-gray-200">
              <div className="flex items-center mb-4">
                <div className="p-2 bg-blue-100 rounded-lg mr-3">
                  <ArrowTrendingUpIcon className="w-5 h-5 text-blue-600" />
                </div>
                <h3 className="text-lg font-semibold text-gray-900">AI Recommendations</h3>
              </div>
              <div className="space-y-3">
                {aiInsights.ai_analysis?.recommendations?.map((rec: any, index: number) => (
                  <div key={index} className={`p-3 rounded-lg border ${
                    rec.priority === 'high' ? 'bg-red-50 border-red-200' : 'bg-blue-50 border-blue-200'
                  }`}>
                    <div className="flex items-start">
                      <div className={`p-1 rounded mr-3 ${
                        rec.priority === 'high' ? 'bg-red-100' : 'bg-blue-100'
                      }`}>
                        <ArrowTrendingUpIcon className={`w-3 h-3 ${
                          rec.priority === 'high' ? 'text-red-600' : 'text-blue-600'
                        }`} />
                      </div>
                      <div className="flex-1">
                        <h4 className="font-medium text-gray-900 text-sm">{rec.title}</h4>
                        <p className="text-xs text-gray-600 mt-1">{rec.description}</p>
                        <span className={`inline-block mt-2 px-2 py-1 text-xs font-medium rounded-full ${
                          rec.priority === 'high' ? 'bg-red-100 text-red-800' : 'bg-blue-100 text-blue-800'
                        }`}>
                          {rec.priority} priority
                        </span>
                      </div>
                    </div>
                  </div>
                ))}
              </div>
            </div>

            {/* Risk Alerts */}
            {aiInsights.ai_analysis?.risks?.length > 0 && (
              <div className="bg-white p-6 rounded-lg border border-gray-200">
                <div className="flex items-center mb-4">
                  <div className="p-2 bg-red-100 rounded-lg mr-3">
                    <ExclamationTriangleIcon className="w-5 h-5 text-red-600" />
                  </div>
                  <h3 className="text-lg font-semibold text-gray-900">Risk Alerts</h3>
                </div>
                <div className="space-y-3">
                  {aiInsights.ai_analysis?.risks?.map((risk: any, index: number) => (
                    <div key={index} className={`p-3 rounded-lg border ${
                      risk.severity === 'high' ? 'bg-red-50 border-red-200' : 'bg-yellow-50 border-yellow-200'
                    }`}>
                      <div className="flex items-start">
                        <div className={`p-1 rounded mr-3 ${
                          risk.severity === 'high' ? 'bg-red-100' : 'bg-yellow-100'
                        }`}>
                          <ExclamationTriangleIcon className={`w-3 h-3 ${
                            risk.severity === 'high' ? 'text-red-600' : 'text-yellow-600'
                          }`} />
                        </div>
                        <div className="flex-1">
                          <h4 className="font-medium text-gray-900 text-sm">{risk.title}</h4>
                          <p className="text-xs text-gray-600 mt-1">{risk.description}</p>
                          <span className={`inline-block mt-2 px-2 py-1 text-xs font-medium rounded-full ${
                            risk.severity === 'high' ? 'bg-red-100 text-red-800' : 'bg-yellow-100 text-yellow-800'
                          }`}>
                            {risk.severity} severity
                          </span>
                        </div>
                      </div>
                    </div>
                  ))}
                </div>
              </div>
            )}
          </div>
        </div>
      )}

      {/* Recent Activity */}
      <div className="mt-8 bg-white p-6 rounded-lg border border-gray-200">
        <h3 className="text-lg font-semibold text-gray-900 mb-4">Recent Activity</h3>
        <div className="space-y-3">
          <div className="flex items-center p-3 bg-gray-50 rounded">
            <CheckCircleIcon className="w-5 h-5 text-green-600 mr-3" />
            <div className="flex-1">
              <p className="text-sm font-medium text-gray-900">New order processed</p>
              <p className="text-xs text-gray-500">Order #12345 - 2 hours ago</p>
            </div>
          </div>
          <div className="flex items-center p-3 bg-gray-50 rounded">
            <ExclamationTriangleIcon className="w-5 h-5 text-yellow-600 mr-3" />
            <div className="flex-1">
              <p className="text-sm font-medium text-gray-900">Low stock alert</p>
              <p className="text-xs text-gray-500">Product SKU-001 - 4 hours ago</p>
            </div>
          </div>
          <div className="flex items-center p-3 bg-gray-50 rounded">
            <UsersIcon className="w-5 h-5 text-blue-600 mr-3" />
            <div className="flex-1">
              <p className="text-sm font-medium text-gray-900">New supplier added</p>
              <p className="text-xs text-gray-500">Supplier XYZ Corp - 6 hours ago</p>
            </div>
          </div>
        </div>
      </div>
    </div>
  );
};

export default AnalyticsDashboard;
