import React from 'react';
import { BrowserRouter as Router, Routes, Route, Navigate } from 'react-router-dom';
import { AuthProvider } from './contexts/AuthContext';
import PrivateRoute from './components/PrivateRoute';
import Layout from './components/Layout';
import Dashboard from './pages/Dashboard';
import Login from './pages/Login';
import InventoryOverview from './pages/Inventory/InventoryOverview';
import Products from './pages/Inventory/Products';
import Suppliers from './pages/Inventory/Suppliers';
import Warehouses from './pages/Inventory/Warehouses';
import RiskAnalytics from './pages/Risk/RiskAnalytics';
import Anomalies from './pages/Risk/Anomalies';
import SupplierKPIs from './pages/Risk/SupplierKPIs';
import PurchaseOrders from './pages/Orders/PurchaseOrders';
import SalesOrders from './pages/Orders/SalesOrders';
import Copilot from './pages/Copilot';

function App() {
  return (
    <AuthProvider>
      <Router>
        <div className="App">
          <Routes>
            <Route path="/login" element={<Login />} />
            <Route path="/" element={
              <PrivateRoute>
                <Layout />
              </PrivateRoute>
            }>
              <Route index element={<Navigate to="/dashboard" replace />} />
              <Route path="dashboard" element={<Dashboard />} />
              <Route path="copilot" element={<Copilot />} />
              
              {/* Inventory Routes */}
              <Route path="inventory" element={<InventoryOverview />} />
              <Route path="inventory/products" element={<Products />} />
              <Route path="inventory/suppliers" element={<Suppliers />} />
              <Route path="inventory/warehouses" element={<Warehouses />} />
              
              {/* Risk Analytics Routes */}
              <Route path="risk" element={<RiskAnalytics />} />
              <Route path="risk/anomalies" element={<Anomalies />} />
              <Route path="risk/supplier-kpis" element={<SupplierKPIs />} />
              
              {/* Orders Routes */}
              <Route path="orders/purchase" element={<PurchaseOrders />} />
              <Route path="orders/sales" element={<SalesOrders />} />
            </Route>
          </Routes>
        </div>
      </Router>
    </AuthProvider>
  );
}

export default App;
