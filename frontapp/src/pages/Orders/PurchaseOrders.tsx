import React, { useState, useEffect } from 'react';
import { orderService } from '../../services/dashboardService';
import { PlusIcon, EyeIcon, CheckIcon, XMarkIcon, TruckIcon } from '@heroicons/react/24/outline';

const PurchaseOrders: React.FC = () => {
  const [orders, setOrders] = useState<any[]>([]);
  const [loading, setLoading] = useState(true);
  const [selectedOrder, setSelectedOrder] = useState<any>(null);

  useEffect(() => {
    fetchOrders();
  }, []);

  const fetchOrders = async () => {
    try {
      const data = await orderService.getPurchaseOrders();
      setOrders(data);
    } catch (error) {
      console.error('Error fetching purchase orders:', error);
    } finally {
      setLoading(false);
    }
  };

  const getStatusColor = (status: string) => {
    switch (status) {
      case 'APPROVED': return 'bg-green-100 text-green-800';
      case 'PENDING': return 'bg-yellow-100 text-yellow-800';
      case 'CANCELLED': return 'bg-red-100 text-red-800';
      case 'DELIVERED': return 'bg-blue-100 text-blue-800';
      default: return 'bg-gray-100 text-gray-800';
    }
  };

  const handleApprove = async (id: string) => {
    try {
      await orderService.approvePurchaseOrder(id);
      fetchOrders();
    } catch (error) {
      console.error('Error approving order:', error);
    }
  };

  const handleCancel = async (id: string) => {
    try {
      await orderService.cancelPurchaseOrder(id);
      fetchOrders();
    } catch (error) {
      console.error('Error cancelling order:', error);
    }
  };

  const handleMarkDelivered = async (id: string) => {
    try {
      await orderService.markPurchaseOrderDelivered(id);
      fetchOrders();
    } catch (error) {
      console.error('Error marking order as delivered:', error);
    }
  };

  if (loading) {
    return (
      <div className="flex items-center justify-center h-64">
        <div className="text-lg text-gray-600">Loading purchase orders...</div>
      </div>
    );
  }

  return (
    <div>
      <div className="mb-8 flex items-center justify-between">
        <div>
          <h1 className="text-2xl font-bold text-gray-900">Purchase Orders</h1>
          <p className="text-gray-600">Manage purchase orders with suppliers</p>
        </div>
        <button className="btn btn-primary flex items-center">
          <PlusIcon className="h-4 w-4 mr-2" />
          Create Order
        </button>
      </div>

      {/* Orders Table */}
      <div className="card">
        <div className="overflow-x-auto">
          <table className="min-w-full divide-y divide-gray-200">
            <thead className="bg-gray-50">
              <tr>
                <th className="px-6 py-3 text-left text-xs font-medium text-gray-500 uppercase tracking-wider">
                  Order ID
                </th>
                <th className="px-6 py-3 text-left text-xs font-medium text-gray-500 uppercase tracking-wider">
                  Supplier
                </th>
                <th className="px-6 py-3 text-left text-xs font-medium text-gray-500 uppercase tracking-wider">
                  Total Amount
                </th>
                <th className="px-6 py-3 text-left text-xs font-medium text-gray-500 uppercase tracking-wider">
                  Status
                </th>
                <th className="px-6 py-3 text-left text-xs font-medium text-gray-500 uppercase tracking-wider">
                  Created Date
                </th>
                <th className="px-6 py-3 text-left text-xs font-medium text-gray-500 uppercase tracking-wider">
                  Actions
                </th>
              </tr>
            </thead>
            <tbody className="bg-white divide-y divide-gray-200">
              {orders.map((order) => (
                <tr key={order.id}>
                  <td className="px-6 py-4 whitespace-nowrap text-sm font-medium text-gray-900">
                    {order.id}
                  </td>
                  <td className="px-6 py-4 whitespace-nowrap text-sm text-gray-500">
                    {order.supplier || 'N/A'}
                  </td>
                  <td className="px-6 py-4 whitespace-nowrap text-sm text-gray-500">
                    ${order.total_amount ? order.total_amount.toFixed(2) : 'N/A'}
                  </td>
                  <td className="px-6 py-4 whitespace-nowrap">
                    <span className={`px-2 inline-flex text-xs leading-5 font-semibold rounded-full ${getStatusColor(order.status)}`}>
                      {order.status}
                    </span>
                  </td>
                  <td className="px-6 py-4 whitespace-nowrap text-sm text-gray-500">
                    {order.created_date ? new Date(order.created_date).toLocaleDateString() : 'N/A'}
                  </td>
                  <td className="px-6 py-4 whitespace-nowrap text-sm font-medium">
                    <button
                      onClick={() => setSelectedOrder(order)}
                      className="text-primary-600 hover:text-primary-900 mr-3"
                    >
                      <EyeIcon className="h-4 w-4" />
                    </button>
                    {order.status === 'PENDING' && (
                      <button
                        onClick={() => handleApprove(order.id)}
                        className="text-green-600 hover:text-green-900 mr-3"
                      >
                        <CheckIcon className="h-4 w-4" />
                      </button>
                    )}
                    {order.status === 'APPROVED' && (
                      <button
                        onClick={() => handleMarkDelivered(order.id)}
                        className="text-blue-600 hover:text-blue-900 mr-3"
                      >
                        <TruckIcon className="h-4 w-4" />
                      </button>
                    )}
                    {order.status !== 'CANCELLED' && order.status !== 'DELIVERED' && (
                      <button
                        onClick={() => handleCancel(order.id)}
                        className="text-red-600 hover:text-red-900"
                      >
                        <XMarkIcon className="h-4 w-4" />
                      </button>
                    )}
                  </td>
                </tr>
              ))}
            </tbody>
          </table>
        </div>
      </div>

      {/* Order Details Modal */}
      {selectedOrder && (
        <div className="fixed inset-0 bg-gray-600 bg-opacity-50 overflow-y-auto h-full w-full z-50">
          <div className="relative top-20 mx-auto p-5 border w-96 shadow-lg rounded-md bg-white">
            <h3 className="text-lg font-bold text-gray-900 mb-4">Order Details</h3>
            <div className="space-y-3">
              <div>
                <span className="font-medium">Order ID:</span> {selectedOrder.id}
              </div>
              <div>
                <span className="font-medium">Supplier:</span> {selectedOrder.supplier || 'N/A'}
              </div>
              <div>
                <span className="font-medium">Total Amount:</span> ${selectedOrder.total_amount ? selectedOrder.total_amount.toFixed(2) : 'N/A'}
              </div>
              <div>
                <span className="font-medium">Status:</span> {selectedOrder.status}
              </div>
              <div>
                <span className="font-medium">Created Date:</span> {selectedOrder.created_date ? new Date(selectedOrder.created_date).toLocaleDateString() : 'N/A'}
              </div>
              {selectedOrder.notes && (
                <div>
                  <span className="font-medium">Notes:</span> {selectedOrder.notes}
                </div>
              )}
            </div>
            <div className="flex justify-end mt-6">
              <button
                onClick={() => setSelectedOrder(null)}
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

export default PurchaseOrders;
