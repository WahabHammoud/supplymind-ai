import React, { useState, useEffect } from 'react';
import { orderService } from '../../services/dashboardService';
import { inventoryService } from '../../services/inventoryService';
import { PlusIcon, EyeIcon, CheckIcon, XMarkIcon, TruckIcon } from '@heroicons/react/24/outline';

type PurchaseOrderFormData = {
  supplier_id: string;
  product_id: string;
  quantity: string;
  unit_cost: string;
  order_date: string;
  delivery_date: string;
  total_amount: string;
  notes: string;
};

const PurchaseOrders: React.FC = () => {
  const [orders, setOrders] = useState<any[]>([]);
  const [supplierMap, setSupplierMap] = useState<Record<string, string>>({});
  const [suppliers, setSuppliers] = useState<Array<{ id: string; name: string }>>([]);
  const [products, setProducts] = useState<Array<{ id: string; name: string; sku?: string; supplier_id?: string; cost?: number }>>([]);
  const [loading, setLoading] = useState(true);
  const [selectedOrder, setSelectedOrder] = useState<any>(null);
  const [showCreateModal, setShowCreateModal] = useState(false);
  const [creating, setCreating] = useState(false);
  const [createForm, setCreateForm] = useState<PurchaseOrderFormData>({
    supplier_id: '',
    product_id: '',
    quantity: '1',
    unit_cost: '',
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
      const [ordersData, suppliersData] = await Promise.all([
        orderService.getPurchaseOrders(),
        inventoryService.getSuppliers(),
      ]);
      const productsData = await inventoryService.getProducts({ page_size: 500 });
      const suppliersArray = Array.isArray(suppliersData) ? suppliersData : suppliersData.results || [];
      const productsArray = Array.isArray(productsData) ? productsData : productsData.results || [];
      const nextSupplierMap: Record<string, string> = {};
      for (const supplier of suppliersArray) {
        if (supplier?.id && supplier?.name) {
          nextSupplierMap[String(supplier.id)] = String(supplier.name);
        }
      }
      setSuppliers(
        suppliersArray
          .filter((supplier: any) => supplier?.id && supplier?.name)
          .map((supplier: any) => ({ id: String(supplier.id), name: String(supplier.name) }))
      );
      setProducts(
        productsArray
          .filter((product: any) => product?.id && product?.name)
          .map((product: any) => ({
            id: String(product.id),
            name: String(product.name),
            sku: product.sku ? String(product.sku) : undefined,
            supplier_id: product.supplier_id ? String(product.supplier_id) : undefined,
            cost: typeof product.cost === 'number' ? product.cost : Number(product.cost || 0),
          }))
      );
      setSupplierMap(nextSupplierMap);
      const data = ordersData;
      setOrders(data);
    } catch (error) {
      console.error('Error fetching purchase orders:', error);
    } finally {
      setLoading(false);
    }
  };

  const resolveSupplierName = (order: any) => {
    if (order?.supplier_name) return order.supplier_name;
    if (order?.supplier && !String(order.supplier).includes('-')) return order.supplier;
    if (order?.supplier_id && supplierMap[order.supplier_id]) return supplierMap[order.supplier_id];
    if (order?.supplier && supplierMap[order.supplier]) return supplierMap[order.supplier];
    return order?.supplier || order?.supplier_id || 'N/A';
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

  const handleCreateOrder = async (e: React.FormEvent) => {
    e.preventDefault();
    const quantity = Number(createForm.quantity);
    const unitCost = Number(createForm.unit_cost);
    const totalAmount = Number(createForm.total_amount);
    if (
      !createForm.order_date ||
      !createForm.product_id ||
      Number.isNaN(quantity) ||
      quantity <= 0 ||
      Number.isNaN(unitCost) ||
      unitCost < 0 ||
      Number.isNaN(totalAmount) ||
      totalAmount <= 0
    ) {
      return;
    }

    const selectedProduct = products.find((p) => p.id === createForm.product_id);
    const supplierId = createForm.supplier_id || selectedProduct?.supplier_id || undefined;

    setCreating(true);
    try {
      await orderService.createPurchaseOrder({
        supplier_id: supplierId,
        product_id: createForm.product_id,
        product_sku: selectedProduct?.sku || undefined,
        product_name: selectedProduct?.name || undefined,
        quantity,
        unit_cost: unitCost,
        subtotal: roundCurrency(quantity * unitCost),
        order_date: createForm.order_date,
        delivery_date: createForm.delivery_date || undefined,
        total_amount: totalAmount,
        currency: 'USD',
        notes: createForm.notes || undefined,
      });
      setShowCreateModal(false);
      setCreateForm({
        supplier_id: '',
        product_id: '',
        quantity: '1',
        unit_cost: '',
        order_date: new Date().toISOString().slice(0, 10),
        delivery_date: '',
        total_amount: '',
        notes: '',
      });
      fetchOrders();
    } catch (error) {
      console.error('Error creating purchase order:', error);
    } finally {
      setCreating(false);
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
                    {resolveSupplierName(order)}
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
                <span className="font-medium">Supplier:</span> {resolveSupplierName(selectedOrder)}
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

      {/* Create Order Modal */}
      {showCreateModal && (
        <div className="fixed inset-0 bg-gray-600 bg-opacity-50 overflow-y-auto h-full w-full z-50">
          <div className="relative top-20 mx-auto p-5 border w-full max-w-md shadow-lg rounded-md bg-white">
            <h3 className="text-lg font-bold text-gray-900 mb-4">Create Purchase Order</h3>
            <form onSubmit={handleCreateOrder} className="space-y-4">
              <div>
                <label className="label">Supplier</label>
                <select
                  className="input"
                  value={createForm.supplier_id}
                  onChange={(e) => {
                    const supplier_id = e.target.value;
                    const keepCurrentProduct = !createForm.product_id
                      || products.some((p) => p.id === createForm.product_id && (!supplier_id || p.supplier_id === supplier_id));
                    setCreateForm({
                      ...createForm,
                      supplier_id,
                      product_id: keepCurrentProduct ? createForm.product_id : '',
                    });
                  }}
                >
                  <option value="">Select supplier (optional)</option>
                  {suppliers.map((supplier) => (
                    <option key={supplier.id} value={supplier.id}>
                      {supplier.name}
                    </option>
                  ))}
                </select>
              </div>
              <div>
                <label className="label">Product</label>
                <select
                  className="input"
                  value={createForm.product_id}
                  onChange={(e) => {
                    const productId = e.target.value;
                    const selectedProduct = products.find((p) => p.id === productId);
                    const nextSupplierId =
                      createForm.supplier_id || selectedProduct?.supplier_id || '';
                    const nextUnitCost =
                      selectedProduct && Number.isFinite(selectedProduct.cost)
                        ? String(selectedProduct.cost ?? '')
                        : createForm.unit_cost;
                    const quantity = Number(createForm.quantity || 0);
                    const unitCost = Number(nextUnitCost || 0);
                    const nextTotal =
                      quantity > 0 && unitCost >= 0 ? String(roundCurrency(quantity * unitCost)) : createForm.total_amount;
                    setCreateForm({
                      ...createForm,
                      product_id: productId,
                      supplier_id: nextSupplierId,
                      unit_cost: nextUnitCost,
                      total_amount: nextTotal,
                    });
                  }}
                  required
                >
                  <option value="">Select product</option>
                  {products
                    .filter((product) => !createForm.supplier_id || product.supplier_id === createForm.supplier_id)
                    .map((product) => (
                      <option key={product.id} value={product.id}>
                        {product.sku ? `${product.sku} - ${product.name}` : product.name}
                      </option>
                    ))}
                </select>
              </div>
              <div className="grid grid-cols-2 gap-3">
                <div>
                  <label className="label">Quantity</label>
                  <input
                    type="number"
                    min="1"
                    step="1"
                    className="input"
                    value={createForm.quantity}
                    onChange={(e) => {
                      const quantity = e.target.value;
                      const unitCost = Number(createForm.unit_cost || 0);
                      const nextQuantity = Number(quantity || 0);
                      const nextTotal =
                        nextQuantity > 0 && unitCost >= 0 ? String(roundCurrency(nextQuantity * unitCost)) : '';
                      setCreateForm({ ...createForm, quantity, total_amount: nextTotal });
                    }}
                    required
                  />
                </div>
                <div>
                  <label className="label">Unit Cost</label>
                  <input
                    type="number"
                    min="0"
                    step="0.01"
                    className="input"
                    value={createForm.unit_cost}
                    onChange={(e) => {
                      const unit_cost = e.target.value;
                      const quantity = Number(createForm.quantity || 0);
                      const nextUnitCost = Number(unit_cost || 0);
                      const nextTotal =
                        quantity > 0 && nextUnitCost >= 0 ? String(roundCurrency(quantity * nextUnitCost)) : '';
                      setCreateForm({ ...createForm, unit_cost, total_amount: nextTotal });
                    }}
                    required
                  />
                </div>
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

const roundCurrency = (value: number) => Math.round(value * 100) / 100;

export default PurchaseOrders;
