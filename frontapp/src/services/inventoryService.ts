import api from './api';
import {
  Product,
  ProductCategory,
  Supplier,
  Warehouse,
  InventoryItem,
  StockAlert,
  StockMovement,
  ProductVariant,
  PaginatedResponse,
} from '../types';

export const inventoryService = {
  // Products
  getProducts: async (): Promise<Product[]> => {
    const response = await api.get('/inventory/products/');
    return response.data;
  },

  getProduct: async (id: string): Promise<Product> => {
    const response = await api.get(`/inventory/products/${id}/`);
    return response.data;
  },

  createProduct: async (product: Partial<Product>): Promise<Product> => {
    const response = await api.post('/inventory/products/', product);
    return response.data;
  },

  updateProduct: async (id: string, product: Partial<Product>): Promise<Product> => {
    const response = await api.put(`/inventory/products/${id}/`, product);
    return response.data;
  },

  deleteProduct: async (id: string): Promise<void> => {
    await api.delete(`/inventory/products/${id}/`);
  },

  // Categories
  getCategories: async (): Promise<ProductCategory[]> => {
    const response = await api.get('/inventory/categories/');
    return response.data;
  },

  createCategory: async (category: Partial<ProductCategory>): Promise<ProductCategory> => {
    const response = await api.post('/inventory/categories/', category);
    return response.data;
  },

  // Suppliers
  getSuppliers: async (): Promise<Supplier[]> => {
    const response = await api.get('/inventory/suppliers/');
    return response.data;
  },

  createSupplier: async (supplier: Partial<Supplier>): Promise<Supplier> => {
    const response = await api.post('/inventory/suppliers/', supplier);
    return response.data;
  },

  updateSupplier: async (id: string, supplier: Partial<Supplier>): Promise<Supplier> => {
    const response = await api.put(`/inventory/suppliers/${id}/`, supplier);
    return response.data;
  },

  deleteSupplier: async (id: string): Promise<void> => {
    await api.delete(`/inventory/suppliers/${id}/`);
  },

  // Warehouses
  getWarehouses: async (): Promise<Warehouse[]> => {
    const response = await api.get('/inventory/warehouses/');
    return response.data;
  },

  createWarehouse: async (warehouse: Partial<Warehouse>): Promise<Warehouse> => {
    const response = await api.post('/inventory/warehouses/', warehouse);
    return response.data;
  },

  updateWarehouse: async (id: string, warehouse: Partial<Warehouse>): Promise<Warehouse> => {
    const response = await api.put(`/inventory/warehouses/${id}/`, warehouse);
    return response.data;
  },

  deleteWarehouse: async (id: string): Promise<void> => {
    await api.delete(`/inventory/warehouses/${id}/`);
  },

  // Inventory Items
  getInventoryItems: async (): Promise<InventoryItem[]> => {
    const response = await api.get('/inventory/inventory/');
    return response.data;
  },

  getInventoryItem: async (id: string): Promise<InventoryItem> => {
    const response = await api.get(`/inventory/inventory/${id}/`);
    return response.data;
  },

  createInventoryItem: async (item: Partial<InventoryItem>): Promise<InventoryItem> => {
    const response = await api.post('/inventory/inventory/', item);
    return response.data;
  },

  updateInventoryItem: async (id: string, item: Partial<InventoryItem>): Promise<InventoryItem> => {
    const response = await api.put(`/inventory/inventory/${id}/`, item);
    return response.data;
  },

  adjustStock: async (id: string, adjustment: { quantity: number; reason?: string }): Promise<InventoryItem> => {
    const response = await api.post(`/inventory/inventory/${id}/adjust_stock/`, adjustment);
    return response.data;
  },

  getLowStockItems: async (): Promise<InventoryItem[]> => {
    const response = await api.get('/inventory/inventory/low_stock/');
    return response.data;
  },

  // Stock Alerts
  getStockAlerts: async (): Promise<StockAlert[]> => {
    const response = await api.get('/inventory/alerts/');
    return response.data;
  },

  getUnresolvedAlerts: async (): Promise<StockAlert[]> => {
    const response = await api.get('/inventory/alerts/unresolved/');
    return response.data;
  },

  createStockAlert: async (alert: Partial<StockAlert>): Promise<StockAlert> => {
    const response = await api.post('/inventory/alerts/', alert);
    return response.data;
  },

  resolveAlert: async (id: string): Promise<StockAlert> => {
    const response = await api.post(`/inventory/alerts/${id}/resolve/`);
    return response.data;
  },

  // Stock Movements
  getStockMovements: async (): Promise<StockMovement[]> => {
    const response = await api.get('/inventory/movements/');
    return response.data;
  },

  getRecentMovements: async (): Promise<StockMovement[]> => {
    const response = await api.get('/inventory/movements/recent/');
    return response.data;
  },

  // Product Variants
  getProductVariants: async (): Promise<ProductVariant[]> => {
    const response = await api.get('/inventory/variants/');
    return response.data;
  },

  createProductVariant: async (variant: Partial<ProductVariant>): Promise<ProductVariant> => {
    const response = await api.post('/inventory/variants/', variant);
    return response.data;
  },
};
