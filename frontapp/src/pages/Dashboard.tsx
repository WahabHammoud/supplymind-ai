import React, { useState, useEffect } from 'react';
import { orderService } from '../services/dashboardService';
import { inventoryService } from '../services/inventoryService';
import { riskService } from '../services/riskService';
import {
  ChartBarIcon,
  CubeIcon,
  ExclamationTriangleIcon,
  ShoppingCartIcon,
  ArrowTrendingDownIcon,
} from '@heroicons/react/24/outline';

interface DashboardStats {
  totalProducts: number;
  totalSuppliers: number;
  totalWarehouses: number;
  lowStockItems: number;
  activeRisks: number;
  pendingOrders: number;
}

const Dashboard: React.FC = () => {
  const [stats, setStats] = useState<DashboardStats>({
    totalProducts: 0,
    totalSuppliers: 0,
    totalWarehouses: 0,
    lowStockItems: 0,
    activeRisks: 0,
    pendingOrders: 0,
  });
  const [loading, setLoading] = useState(true);

  useEffect(() => {
    const fetchDashboardData = async () => {
      try {
        // Use the new MongoDB-based dashboard API instead of individual service calls
        const dashboardService = await import('../services/dashboardService');
        const dashboardData = await dashboardService.dashboardService.getDashboardData();

        if (dashboardData.success && dashboardData.data) {
          const data = dashboardData.data;
          setStats({
            totalProducts: data.total_products || 0,
            totalSuppliers: data.total_suppliers || 0,
            totalWarehouses: data.total_warehouses || 0,
            lowStockItems: data.low_stock_items || 0,
            activeRisks: data.active_risks || 0,
            pendingOrders: data.pending_orders || 0,
          });
        } else {
          // Fallback to individual API calls if dashboard API fails
          const [products, suppliers, warehouses, lowStock, risks, purchaseOrderAnalytics] = await Promise.all([
            inventoryService.getProducts(),
            inventoryService.getSuppliers(),
            inventoryService.getWarehouses(),
            inventoryService.getLowStockItems(),
            riskService.getRiskEvents(),
            orderService.getPurchaseOrderAnalytics(),
          ]);

          // Handle paginated responses
          const productsArray = Array.isArray(products) ? products : products.results || [];
          const suppliersArray = Array.isArray(suppliers) ? suppliers : suppliers.results || [];
          const warehousesArray = Array.isArray(warehouses) ? warehouses : warehouses.results || [];
          const risksArray = Array.isArray(risks) ? risks : risks.results || [];

          setStats({
            totalProducts: productsArray.length,
            totalSuppliers: suppliersArray.length,
            totalWarehouses: warehousesArray.length,
            lowStockItems: lowStock.length,
            activeRisks: risksArray.filter(r => r.status === 'OPEN' || r.status === 'INVESTIGATING').length,
            pendingOrders: purchaseOrderAnalytics?.pending_orders || 0,
          });
        }
      } catch (error) {
        console.error('Error fetching dashboard data:', error);
        // Set default values if all APIs fail
        setStats({
          totalProducts: 0,
          totalSuppliers: 0,
          totalWarehouses: 0,
          lowStockItems: 0,
          activeRisks: 0,
          pendingOrders: 0,
        });
      } finally {
        setLoading(false);
      }
    };

    fetchDashboardData();
  }, []);

  const statCards = [
    {
      name: 'Total Products',
      value: stats.totalProducts,
      icon: CubeIcon,
      color: 'bg-blue-500',
      trend: null,
    },
    {
      name: 'Suppliers',
      value: stats.totalSuppliers,
      icon: ChartBarIcon,
      color: 'bg-green-500',
      trend: null,
    },
    {
      name: 'Warehouses',
      value: stats.totalWarehouses,
      icon: CubeIcon,
      color: 'bg-purple-500',
      trend: null,
    },
    {
      name: 'Low Stock Items',
      value: stats.lowStockItems,
      icon: ArrowTrendingDownIcon,
      color: 'bg-red-500',
      trend: 'warning',
    },
    {
      name: 'Active Risks',
      value: stats.activeRisks,
      icon: ExclamationTriangleIcon,
      color: 'bg-orange-500',
      trend: 'warning',
    },
    {
      name: 'Pending Orders',
      value: stats.pendingOrders,
      icon: ShoppingCartIcon,
      color: 'bg-indigo-500',
      trend: null,
    },
  ];

  if (loading) {
    return (
      <div className="flex items-center justify-center h-64">
        <div className="text-lg text-gray-600">Loading dashboard...</div>
      </div>
    );
  }

  return (
    <div>
      <div className="mb-8">
        <h1 className="text-2xl font-bold text-gray-900">Dashboard</h1>
        <p className="text-gray-600">Welcome to SupplyMind AI - Your Supply Chain Management System</p>
      </div>

      {/* Stats Grid */}
      <div className="grid grid-cols-1 gap-5 sm:grid-cols-2 lg:grid-cols-3 xl:grid-cols-6">
        {statCards.map((stat) => (
          <div key={stat.name} className="card p-4">
            <div className="flex items-center">
              <div className={`flex-shrink-0 p-3 rounded-lg ${stat.color}`}>
                <stat.icon className="h-6 w-6 text-white" />
              </div>
              <div className="ml-4">
                <p className="text-sm font-medium text-gray-600">{stat.name}</p>
                <p className="text-2xl font-semibold text-gray-900">{stat.value}</p>
              </div>
            </div>
            {stat.trend === 'warning' && stat.value > 0 && (
              <div className="mt-2">
                <span className="text-xs text-red-600 font-medium">Requires attention</span>
              </div>
            )}
          </div>
        ))}
      </div>

      {/* Quick Actions */}
      <div className="mt-8 grid grid-cols-1 gap-6 lg:grid-cols-2">
        <div className="card">
          <h3 className="text-lg font-medium text-gray-900 mb-4">Quick Actions</h3>
          <div className="space-y-3">
            <button className="w-full text-left px-4 py-3 border border-gray-200 rounded-lg hover:bg-gray-50 transition-colors">
              <div className="flex items-center justify-between">
                <span className="text-sm font-medium text-gray-900">Add New Product</span>
                <span className="text-gray-400">→</span>
              </div>
            </button>
            <button className="w-full text-left px-4 py-3 border border-gray-200 rounded-lg hover:bg-gray-50 transition-colors">
              <div className="flex items-center justify-between">
                <span className="text-sm font-medium text-gray-900">Create Purchase Order</span>
                <span className="text-gray-400">→</span>
              </div>
            </button>
            <button className="w-full text-left px-4 py-3 border border-gray-200 rounded-lg hover:bg-gray-50 transition-colors">
              <div className="flex items-center justify-between">
                <span className="text-sm font-medium text-gray-900">View Low Stock Alerts</span>
                <span className="text-gray-400">→</span>
              </div>
            </button>
          </div>
        </div>

        <div className="card">
          <h3 className="text-lg font-medium text-gray-900 mb-4">Recent Activity</h3>
          <div className="space-y-3">
            <div className="flex items-center space-x-3">
              <div className="flex-shrink-0 w-2 h-2 bg-green-500 rounded-full"></div>
              <p className="text-sm text-gray-600">System health check passed</p>
            </div>
            <div className="flex items-center space-x-3">
              <div className="flex-shrink-0 w-2 h-2 bg-blue-500 rounded-full"></div>
              <p className="text-sm text-gray-600">Inventory sync completed</p>
            </div>
            <div className="flex items-center space-x-3">
              <div className="flex-shrink-0 w-2 h-2 bg-orange-500 rounded-full"></div>
              <p className="text-sm text-gray-600">3 low stock alerts detected</p>
            </div>
          </div>
        </div>
      </div>
    </div>
  );
};

export default Dashboard;
