import React, { useState, useEffect } from 'react';
import { orderService } from '../../services/dashboardService';
import { PlusIcon, EyeIcon, CheckIcon, XMarkIcon, TruckIcon } from '@heroicons/react/24/outline';

type SalesOrderFormData = {
  customer_name: string;
  order_date: string;
  delivery_date: string;
  total_amount: string;
  notes: string;
};

const SalesOrders: React.FC = () => {
  const [orders, setOrders] = useState<any[]>([]);
  const [loading, setLoading] = useState(true);
  const [selectedOrder, setSelectedOrder] = useState<any>(null);
  const [showCreateModal, setShowCreateModal] = useState(false);
  const [creating, setCreating] = useState(false);
  const [createForm, setCreateForm] = useState<SalesOrderFormData>({
    customer_name: '',
    order_date: new Date().toISOString().slice(0, 10),
    delivery_date: '',
    total_amount: '',
    notes: '',
  });

  useEffect(() => {
    fetchOrders();
  }, []);

  const fetchOrders = async () => {
    try {
      const data = await orderService.getSalesOrders();
      setOrders(data);
    } catch (error) {
      console.error('Error fetching sales orders:', error);
    } finally {
      setLoading(false);
    }
  };

  const getStatusColor = (status: string) => {
    switch (status) {
      case 'CONFIRMED': return 'bg-green-100 text-green-800';
      case 'PENDING': return 'bg-yellow-100 text-yellow-800';
      case 'CANCELLED': return 'bg-red-100 text-red-800';
      case 'DELIVERED': return 'bg-blue-100 text-blue-800';
      case 'SHIPPED': return 'bg-purple-100 text-purple-800';
      default: return 'bg-gray-100 text-gray-800';
    }
  };

  const handleConfirm = async (id: string) => {
    try {
      await orderService.confirmSalesOrder(id);
      fetchOrders();
    } catch (error) {
      console.error('Error confirming order:', error);
    }
  };

  const handleShip = async (id: string) => {
    try {
      await orderService.shipSalesOrder(id);
      fetchOrders();
    } catch (error) {
      console.error('Error shipping order:', error);
    }
  };

  const handleDeliver = async (id: string) => {
    try {
      await orderService.deliverSalesOrder(id);
      fetchOrders();
    } catch (error) {
      console.error('Error delivering order:', error);
    }
  };

  const handleCancel = async (id: string) => {
    try {
      await orderService.cancelSalesOrder(id);
      fetchOrders();
    } catch (error) {
      console.error('Error cancelling order:', error);
    }
  };

  const handleCreateOrder = async (e: React.FormEvent) => {
    e.preventDefault();
    const totalAmount = Number(createForm.total_amount);
    if (!createForm.order_date || Number.isNaN(totalAmount) || totalAmount <= 0) {
      return;
    }

    setCreating(true);
    try {
      await orderService.createSalesOrder({
        customer_name: createForm.customer_name || undefined,
        order_date: createForm.order_date,
        delivery_date: createForm.delivery_date || undefined,
        total_amount: totalAmount,
        notes: createForm.notes || undefined,
      });
      setShowCreateModal(false);
      setCreateForm({
        customer_name: '',
        order_date: new Date().toISOString().slice(0, 10),
        delivery_date: '',
        total_amount: '',
        notes: '',
      });
      fetchOrders();
    } catch (error) {
      console.error('Error creating sales order:', error);
    } finally {
      setCreating(false);
    }
  };

  if (loading) {
    return (
      <div className="flex items-center justify-center h-64">
        <div className="text-lg text-gray-600">Loading sales orders...</div>
      </div>
    );
  }

  return (
    <div>
      <div className="mb-8 flex items-center justify-between">
        <div>
          <h1 className="text-2xl font-bold text-gray-900">Sales Orders</h1>
          <p className="text-gray-600">Manage customer sales orders</p>
        </div>
        <button
          className="btn btn-primary flex items-center"
          onClick={() => setShowCreateModal(true)}
        >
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
                  Customer
                </th>
                <th className="px-6 py-3 text-left text-xs font-medium text-gray-500 uppercase tracking-wider">
                  Total Amount
                </th>
                <th className="px-6 py-3 text-left text-xs font-medium text-gray-500 uppercase tracking-wider">
                  Status
                </th>
                <th className="px-6 py-3 text-left text-xs font-medium text-gray-500 uppercase tracking-wider">
                  Order Date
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
                    {order.customer || 'N/A'}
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
                    {order.order_date ? new Date(order.order_date).toLocaleDateString() : 'N/A'}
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
                        onClick={() => handleConfirm(order.id)}
                        className="text-green-600 hover:text-green-900 mr-3"
                      >
                        <CheckIcon className="h-4 w-4" />
                      </button>
                    )}
                    {order.status === 'CONFIRMED' && (
                      <button
                        onClick={() => handleShip(order.id)}
                        className="text-blue-600 hover:text-blue-900 mr-3"
                      >
                        <TruckIcon className="h-4 w-4" />
                      </button>
                    )}
                    {order.status === 'SHIPPED' && (
                      <button
                        onClick={() => handleDeliver(order.id)}
                        className="text-purple-600 hover:text-purple-900 mr-3"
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
                <span className="font-medium">Customer:</span> {selectedOrder.customer || 'N/A'}
              </div>
              <div>
                <span className="font-medium">Total Amount:</span> ${selectedOrder.total_amount ? selectedOrder.total_amount.toFixed(2) : 'N/A'}
              </div>
              <div>
                <span className="font-medium">Status:</span> {selectedOrder.status}
              </div>
              <div>
                <span className="font-medium">Order Date:</span> {selectedOrder.order_date ? new Date(selectedOrder.order_date).toLocaleDateString() : 'N/A'}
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

      {/* Create Order Modal */}
      {showCreateModal && (
        <div className="fixed inset-0 bg-gray-600 bg-opacity-50 overflow-y-auto h-full w-full z-50">
          <div className="relative top-20 mx-auto p-5 border w-full max-w-md shadow-lg rounded-md bg-white">
            <h3 className="text-lg font-bold text-gray-900 mb-4">Create Sales Order</h3>
            <form onSubmit={handleCreateOrder} className="space-y-4">
              <div>
                <label className="label">Customer Name</label>
                <input
                  type="text"
                  className="input"
                  value={createForm.customer_name}
                  onChange={(e) => setCreateForm({ ...createForm, customer_name: e.target.value })}
                  placeholder="Optional"
                />
              </div>
              <div>
                <label className="label">Order Date</label>
                <input
                  type="date"
                  className="input"
                  value={createForm.order_date}
                  onChange={(e) => setCreateForm({ ...createForm, order_date: e.target.value })}
                  required
                />
              </div>
              <div>
                <label className="label">Delivery Date</label>
                <input
                  type="date"
                  className="input"
                  value={createForm.delivery_date}
                  onChange={(e) => setCreateForm({ ...createForm, delivery_date: e.target.value })}
                />
              </div>
              <div>
                <label className="label">Total Amount</label>
                <input
                  type="number"
                  min="0"
                  step="0.01"
                  className="input"
                  value={createForm.total_amount}
                  onChange={(e) => setCreateForm({ ...createForm, total_amount: e.target.value })}
                  required
                />
              </div>
              <div>
                <label className="label">Notes</label>
                <textarea
                  className="input"
                  rows={3}
                  value={createForm.notes}
                  onChange={(e) => setCreateForm({ ...createForm, notes: e.target.value })}
                />
              </div>
              <div className="flex justify-end space-x-3 pt-2">
                <button
                  type="button"
                  onClick={() => setShowCreateModal(false)}
                  className="btn btn-secondary"
                  disabled={creating}
                >
                  Cancel
                </button>
                <button type="submit" className="btn btn-primary" disabled={creating}>
                  {creating ? 'Creating...' : 'Create'}
                </button>
              </div>
            </form>
          </div>
        </div>
      )}
    </div>
  );
};

export default SalesOrders;
