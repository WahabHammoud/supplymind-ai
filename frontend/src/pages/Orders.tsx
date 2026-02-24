import React from 'react';
import OrdersTable from '../components/OrdersTable';

interface Order {
  id: string;
  order_number: string;
  customer_name: string;
  created_at: string;
  item_count: number;
  total_amount: number;
  status: 'pending' | 'processing' | 'shipped' | 'delivered' | 'cancelled';
}

const dummyOrders: Order[] = []; // Replace with fetched data as needed

const Orders: React.FC = () => {
  return (
    <div className="p-6">
      <h1 className="text-2xl font-semibold mb-4">Orders</h1>
      <OrdersTable orders={dummyOrders} />
    </div>
  );
};

export default Orders;
