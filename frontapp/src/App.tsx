import React from 'react';
import { BrowserRouter as Router, Routes, Route, Navigate } from 'react-router-dom';
import Layout from './components/Layout';
import Dashboard from './pages/Dashboard';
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
import EnhancedCopilot from './pages/EnhancedCopilot';
import AnomalyDashboard from './pages/AnomalyDashboard';
import AnalyticsDashboard from './pages/AnalyticsDashboard';
import AIDashboard from './pages/AIDashboard';

function App() {
  return (
    <Router>
      <div className="App">
        <Routes>
          <Route path="/" element={<Layout />}>
            <Route index element={<Navigate to="/dashboard" replace />} />
            <Route path="dashboard" element={<Dashboard />} />
            <Route path="analytics" element={<AnalyticsDashboard />} />
            <Route path="ai-dashboard" element={<AIDashboard />} />
            <Route path="copilot" element={<EnhancedCopilot />} />
            <Route path="copilot/basic" element={<Copilot />} />
            <Route path="anomalies" element={<AnomalyDashboard />} />
            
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
  );
}

export default App;
