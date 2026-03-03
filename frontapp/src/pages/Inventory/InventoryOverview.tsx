import React, { useState, useEffect } from 'react';
import { Link } from 'react-router-dom';
import { inventoryService } from '../../services/inventoryService';
import { InventoryItem, StockAlert } from '../../types';
import { 
  CubeIcon, 
  ExclamationTriangleIcon,
  ArrowTrendingDownIcon,
  PlusIcon 
} from '@heroicons/react/24/outline';

const InventoryOverview: React.FC = () => {
  const [inventoryItems, setInventoryItems] = useState<InventoryItem[]>([]);
  const [lowStockItems, setLowStockItems] = useState<InventoryItem[]>([]);
  const [alerts, setAlerts] = useState<StockAlert[]>([]);
  const [loading, setLoading] = useState(true);

  useEffect(() => {
    const fetchData = async () => {
      try {
        const [items, lowStock, stockAlerts] = await Promise.all([
          inventoryService.getInventoryItems(),
          inventoryService.getLowStockItems(),
          inventoryService.getUnresolvedAlerts(),
        ]);

        // Handle paginated response for items
        const itemsArray = Array.isArray(items) ? items : items.results || [];

        setInventoryItems(itemsArray);
        setLowStockItems(lowStock);
        setAlerts(stockAlerts);
      } catch (error) {
        console.error('Error fetching inventory data:', error);
      } finally {
        setLoading(false);
      }
    };

    fetchData();
  }, []);

  const totalValue = inventoryItems.reduce((sum, item) => {
    // This would need price data from products
    return sum + (item.quantity * 100); // Mock price
  }, 0);

  const stats = [
    {
      name: 'Total Items',
      value: inventoryItems.length,
      icon: CubeIcon,
      color: 'bg-blue-500',
    },
    {
      name: 'Low Stock Items',
      value: lowStockItems.length,
      icon: ArrowTrendingDownIcon,
      color: 'bg-red-500',
    },
    {
      name: 'Active Alerts',
      value: alerts.length,
      icon: ExclamationTriangleIcon,
      color: 'bg-orange-500',
    },
    {
      name: 'Total Value',
      value: `$${totalValue.toLocaleString()}`,
      icon: CubeIcon,
      color: 'bg-green-500',
    },
  ];

  if (loading) {
    return (
      <div className="flex items-center justify-center h-64">
        <div className="text-lg text-gray-600">Loading inventory data...</div>
      </div>
    );
  }

  return (
    <div>
      <div className="mb-8 flex items-center justify-between">
        <div>
          <h1 className="text-2xl font-bold text-gray-900">Inventory Management</h1>
          <p className="text-gray-600">Manage your products, stock levels, and warehouse inventory</p>
        </div>
        <div className="flex space-x-3">
          <Link
            to="/inventory/products"
            className="btn btn-primary flex items-center"
          >
            <PlusIcon className="h-4 w-4 mr-2" />
            Add Product
          </Link>
        </div>
      </div>

      {/* Stats Grid */}
      <div className="grid grid-cols-1 gap-5 sm:grid-cols-2 lg:grid-cols-4 mb-8">
        {stats.map((stat) => (
          <div key={stat.name} className="card">
            <div className="flex items-center">
              <div className={`flex-shrink-0 p-3 rounded-lg ${stat.color}`}>
                <stat.icon className="h-6 w-6 text-white" />
              </div>
              <div className="ml-4">
                <p className="text-sm font-medium text-gray-600">{stat.name}</p>
                <p className="text-2xl font-semibold text-gray-900">{stat.value}</p>
              </div>
            </div>
          </div>
        ))}
      </div>

      {/* Low Stock Items */}
      {lowStockItems.length > 0 && (
        <div className="card mb-8">
          <h3 className="text-lg font-medium text-gray-900 mb-4 flex items-center">
            <ExclamationTriangleIcon className="h-5 w-5 text-red-500 mr-2" />
            Low Stock Items
          </h3>
          <div className="overflow-x-auto">
            <table className="min-w-full divide-y divide-gray-200">
              <thead className="bg-gray-50">
                <tr>
                  <th className="px-6 py-3 text-left text-xs font-medium text-gray-500 uppercase tracking-wider">
                    Product
                  </th>
                  <th className="px-6 py-3 text-left text-xs font-medium text-gray-500 uppercase tracking-wider">
                    Warehouse
                  </th>
                  <th className="px-6 py-3 text-left text-xs font-medium text-gray-500 uppercase tracking-wider">
                    Current Stock
                  </th>
                  <th className="px-6 py-3 text-left text-xs font-medium text-gray-500 uppercase tracking-wider">
                    Reorder Point
                  </th>
                  <th className="px-6 py-3 text-left text-xs font-medium text-gray-500 uppercase tracking-wider">
                    Status
                  </th>
                </tr>
              </thead>
              <tbody className="bg-white divide-y divide-gray-200">
                {lowStockItems.slice(0, 5).map((item) => (
                  <tr key={item.id}>
                    <td className="px-6 py-4 whitespace-nowrap text-sm font-medium text-gray-900">
                      {item.product_name || `Product ${item.product_id}`}
                    </td>
                    <td className="px-6 py-4 whitespace-nowrap text-sm text-gray-500">
                      {item.warehouse_name || `Warehouse ${item.warehouse_id}`}
                    </td>
                    <td className="px-6 py-4 whitespace-nowrap text-sm text-gray-500">
                      {item.quantity}
                    </td>
                    <td className="px-6 py-4 whitespace-nowrap text-sm text-gray-500">
                      {item.reorder_point}
                    </td>
                    <td className="px-6 py-4 whitespace-nowrap">
                      <span className="px-2 inline-flex text-xs leading-5 font-semibold rounded-full bg-red-100 text-red-800">
                        Low Stock
                      </span>
                    </td>
                  </tr>
                ))}
              </tbody>
            </table>
          </div>
          {lowStockItems.length > 5 && (
            <div className="mt-4 text-center">
              <Link
                to="/inventory/products"
                className="text-primary-600 hover:text-primary-800 text-sm font-medium"
              >
                View all low stock items →
              </Link>
            </div>
          )}
        </div>
      )}

      {/* Recent Alerts */}
      {alerts.length > 0 && (
        <div className="card mb-8">
          <h3 className="text-lg font-medium text-gray-900 mb-4 flex items-center">
            <ExclamationTriangleIcon className="h-5 w-5 text-orange-500 mr-2" />
            Recent Stock Alerts
          </h3>
          <div className="space-y-3">
            {alerts.slice(0, 5).map((alert) => (
              <div key={alert.id} className="flex items-center justify-between p-3 bg-orange-50 border border-orange-200 rounded-lg">
                <div className="flex items-center space-x-3">
                  <ExclamationTriangleIcon className="h-5 w-5 text-orange-500" />
                  <div>
                    <p className="text-sm font-medium text-gray-900">{alert.alert_type}</p>
                    <p className="text-sm text-gray-600">{alert.message}</p>
                  </div>
                </div>
                <span className="px-2 py-1 text-xs font-medium rounded-full bg-orange-100 text-orange-800">
                  {alert.is_resolved ? 'Resolved' : 'Active'}
                </span>
              </div>
            ))}
          </div>
          {alerts.length > 5 && (
            <div className="mt-4 text-center">
              <Link
                to="/inventory/alerts"
                className="text-primary-600 hover:text-primary-800 text-sm font-medium"
              >
                View all alerts →
              </Link>
            </div>
          )}
        </div>
      )}

      {/* Quick Actions */}
      <div className="grid grid-cols-1 gap-6 lg:grid-cols-3">
        <Link
          to="/inventory/products"
          className="card hover:shadow-md transition-shadow cursor-pointer"
        >
          <div className="flex items-center space-x-3">
            <CubeIcon className="h-8 w-8 text-blue-500" />
            <div>
              <h3 className="text-lg font-medium text-gray-900">Products</h3>
              <p className="text-sm text-gray-600">Manage product catalog</p>
            </div>
          </div>
        </Link>

        <Link
          to="/inventory/suppliers"
          className="card hover:shadow-md transition-shadow cursor-pointer"
        >
          <div className="flex items-center space-x-3">
            <CubeIcon className="h-8 w-8 text-green-500" />
            <div>
              <h3 className="text-lg font-medium text-gray-900">Suppliers</h3>
              <p className="text-sm text-gray-600">Manage supplier relationships</p>
            </div>
          </div>
        </Link>

        <Link
          to="/inventory/warehouses"
          className="card hover:shadow-md transition-shadow cursor-pointer"
        >
          <div className="flex items-center space-x-3">
            <CubeIcon className="h-8 w-8 text-purple-500" />
            <div>
              <h3 className="text-lg font-medium text-gray-900">Warehouses</h3>
              <p className="text-sm text-gray-600">Manage warehouse locations</p>
            </div>
          </div>
        </Link>
      </div>
    </div>
  );
};

export default InventoryOverview;
