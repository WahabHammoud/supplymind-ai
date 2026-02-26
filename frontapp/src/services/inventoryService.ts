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
  // Products with enhanced endpoints
  getProducts: async (params?: {
    page?: number;
    page_size?: number;
    category_id?: string;
    supplier_id?: string;
    is_active?: boolean;
    search?: string;
  }): Promise<PaginatedResponse<Product>> => {
    const response = await api.get('/inventory/products/', { params });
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

  patchProduct: async (id: string, product: Partial<Product>): Promise<Product> => {
    const response = await api.patch(`/inventory/products/${id}/`, product);
    return response.data;
  },

  deleteProduct: async (id: string): Promise<void> => {
    await api.delete(`/inventory/products/${id}/`);
  },

  activateProduct: async (id: string): Promise<Product> => {
    const response = await api.post(`/inventory/products/${id}/activate/`);
    return response.data;
  },

  deactivateProduct: async (id: string): Promise<Product> => {
    const response = await api.post(`/inventory/products/${id}/deactivate/`);
    return response.data;
  },

  // Product Variants
  getProductVariants: async (params?: {
    page?: number;
    page_size?: number;
    product_id?: string;
  }): Promise<PaginatedResponse<ProductVariant>> => {
    const response = await api.get('/inventory/variants/', { params });
    return response.data;
  },

  getProductVariant: async (id: string): Promise<ProductVariant> => {
    const response = await api.get(`/inventory/variants/${id}/`);
    return response.data;
  },

  createProductVariant: async (variant: Partial<ProductVariant>): Promise<ProductVariant> => {
    const response = await api.post('/inventory/variants/', variant);
    return response.data;
  },

  updateProductVariant: async (id: string, variant: Partial<ProductVariant>): Promise<ProductVariant> => {
    const response = await api.put(`/inventory/variants/${id}/`, variant);
    return response.data;
  },

  patchProductVariant: async (id: string, variant: Partial<ProductVariant>): Promise<ProductVariant> => {
    const response = await api.patch(`/inventory/variants/${id}/`, variant);
    return response.data;
  },

  deleteProductVariant: async (id: string): Promise<void> => {
    await api.delete(`/inventory/variants/${id}/`);
  },

  // Categories
  getCategories: async (params?: {
    page?: number;
    page_size?: number;
    parent_category_id?: string;
  }): Promise<PaginatedResponse<ProductCategory>> => {
    const response = await api.get('/inventory/categories/', { params });
    return response.data;
  },

  getCategory: async (id: string): Promise<ProductCategory> => {
    const response = await api.get(`/inventory/categories/${id}/`);
    return response.data;
  },

  createCategory: async (category: Partial<ProductCategory>): Promise<ProductCategory> => {
    const response = await api.post('/inventory/categories/', category);
    return response.data;
  },

  updateCategory: async (id: string, category: Partial<ProductCategory>): Promise<ProductCategory> => {
    const response = await api.put(`/inventory/categories/${id}/`, category);
    return response.data;
  },

  patchCategory: async (id: string, category: Partial<ProductCategory>): Promise<ProductCategory> => {
    const response = await api.patch(`/inventory/categories/${id}/`, category);
    return response.data;
  },

  deleteCategory: async (id: string): Promise<void> => {
    await api.delete(`/inventory/categories/${id}/`);
  },

  // Suppliers with enhanced endpoints
  getSuppliers: async (params?: {
    page?: number;
    page_size?: number;
    is_active?: boolean;
    rating?: number;
  }): Promise<PaginatedResponse<Supplier>> => {
    const response = await api.get('/inventory/suppliers/', { params });
    return response.data;
  },

  getSupplier: async (id: string): Promise<Supplier> => {
    const response = await api.get(`/inventory/suppliers/${id}/`);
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

  patchSupplier: async (id: string, supplier: Partial<Supplier>): Promise<Supplier> => {
    const response = await api.patch(`/inventory/suppliers/${id}/`, supplier);
    return response.data;
  },

  deleteSupplier: async (id: string): Promise<void> => {
    await api.delete(`/inventory/suppliers/${id}/`);
  },

  getSupplierProducts: async (id: string): Promise<Product[]> => {
    const response = await api.get(`/inventory/suppliers/${id}/products/`);
    return response.data;
  },

  // Warehouses with enhanced endpoints
  getWarehouses: async (params?: {
    page?: number;
    page_size?: number;
    is_active?: boolean;
    location?: string;
  }): Promise<PaginatedResponse<Warehouse>> => {
    const response = await api.get('/inventory/warehouses/', { params });
    return response.data;
  },

  getWarehouse: async (id: string): Promise<Warehouse> => {
    const response = await api.get(`/inventory/warehouses/${id}/`);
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

  patchWarehouse: async (id: string, warehouse: Partial<Warehouse>): Promise<Warehouse> => {
    const response = await api.patch(`/inventory/warehouses/${id}/`, warehouse);
    return response.data;
  },

  deleteWarehouse: async (id: string): Promise<void> => {
    await api.delete(`/inventory/warehouses/${id}/`);
  },

  getWarehouseInventory: async (id: string, params?: {
    page?: number;
    page_size?: number;
    low_stock?: boolean;
  }): Promise<PaginatedResponse<InventoryItem>> => {
    const response = await api.get(`/inventory/warehouses/${id}/inventory/`, { params });
    return response.data;
  },

  getWarehouseStockSummary: async (id: string): Promise<{
    total_items: number;
    total_value: number;
    low_stock_count: number;
    out_of_stock_count: number;
    categories: Array<{
      category: string;
      item_count: number;
      total_value: number;
    }>;
  }> => {
    const response = await api.get(`/inventory/warehouses/${id}/stock_summary/`);
    return response.data;
  },

  // Inventory Items with enhanced endpoints
  getInventoryItems: async (params?: {
    page?: number;
    page_size?: number;
    product_id?: string;
    warehouse_id?: string;
    low_stock?: boolean;
  }): Promise<PaginatedResponse<InventoryItem>> => {
    const response = await api.get('/inventory/inventory/', { params });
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

  patchInventoryItem: async (id: string, item: Partial<InventoryItem>): Promise<InventoryItem> => {
    const response = await api.patch(`/inventory/inventory/${id}/`, item);
    return response.data;
  },

  deleteInventoryItem: async (id: string): Promise<void> => {
    await api.delete(`/inventory/inventory/${id}/`);
  },

  adjustStock: async (id: string, adjustment: {
    quantity: number;
    reason?: string;
    reference_number?: string;
  }): Promise<InventoryItem> => {
    const response = await api.post(`/inventory/inventory/${id}/adjust_stock/`, adjustment);
    return response.data;
  },

  getLowStockItems: async (params?: {
    warehouse_id?: string;
    critical_only?: boolean;
  }): Promise<InventoryItem[]> => {
    const response = await api.get('/inventory/inventory/low_stock/', { params });
    return response.data;
  },

  // Stock Alerts with enhanced endpoints
  getStockAlerts: async (params?: {
    page?: number;
    page_size?: number;
    alert_type?: string;
    is_resolved?: boolean;
    inventory_item_id?: string;
  }): Promise<PaginatedResponse<StockAlert>> => {
    const response = await api.get('/inventory/alerts/', { params });
    return response.data;
  },

  getStockAlert: async (id: string): Promise<StockAlert> => {
    const response = await api.get(`/inventory/alerts/${id}/`);
    return response.data;
  },

  createStockAlert: async (alert: Partial<StockAlert>): Promise<StockAlert> => {
    const response = await api.post('/inventory/alerts/', alert);
    return response.data;
  },

  updateStockAlert: async (id: string, alert: Partial<StockAlert>): Promise<StockAlert> => {
    const response = await api.put(`/inventory/alerts/${id}/`, alert);
    return response.data;
  },

  patchStockAlert: async (id: string, alert: Partial<StockAlert>): Promise<StockAlert> => {
    const response = await api.patch(`/inventory/alerts/${id}/`, alert);
    return response.data;
  },

  deleteStockAlert: async (id: string): Promise<void> => {
    await api.delete(`/inventory/alerts/${id}/`);
  },

  resolveAlert: async (id: string, resolution?: {
    notes?: string;
    resolved_by?: string;
  }): Promise<StockAlert> => {
    const response = await api.post(`/inventory/alerts/${id}/resolve/`, resolution);
    return response.data;
  },

  getUnresolvedAlerts: async (params?: {
    alert_type?: string;
    critical_only?: boolean;
  }): Promise<StockAlert[]> => {
    const response = await api.get('/inventory/alerts/unresolved/', { params });
    return response.data;
  },

  // Stock Movements with enhanced endpoints
  getStockMovements: async (params?: {
    page?: number;
    page_size?: number;
    inventory_item_id?: string;
    movement_type?: string;
    start_date?: string;
    end_date?: string;
  }): Promise<PaginatedResponse<StockMovement>> => {
    const response = await api.get('/inventory/movements/', { params });
    return response.data;
  },

  getStockMovement: async (id: string): Promise<StockMovement> => {
    const response = await api.get(`/inventory/movements/${id}/`);
    return response.data;
  },

  getRecentMovements: async (params?: {
    days?: number;
    warehouse_id?: string;
    movement_type?: string;
  }): Promise<StockMovement[]> => {
    const response = await api.get('/inventory/movements/recent/', { params });
    return response.data;
  },

  // Bulk Operations
  bulkUpdateProducts: async (updates: Array<{
    id: string;
    updates: Partial<Product>;
  }>): Promise<{
    updated: Array<{ id: string; success: boolean; error?: string }>;
    failed: Array<{ id: string; error: string }>;
  }> => {
    const response = await api.post('/inventory/products/bulk_update/', { updates });
    return response.data;
  },

  bulkAdjustStock: async (adjustments: Array<{
    inventory_item_id: string;
    quantity: number;
    reason?: string;
    reference_number?: string;
  }>): Promise<{
    adjusted: Array<{ inventory_item_id: string; success: boolean; error?: string }>;
    failed: Array<{ inventory_item_id: string; error: string }>;
  }> => {
    const response = await api.post('/inventory/inventory/bulk_adjust_stock/', { adjustments });
    return response.data;
  },

  // Export and Reporting
  exportInventoryReport: async (params: {
    format: 'csv' | 'excel' | 'pdf';
    warehouse_id?: string;
    include_zero_stock?: boolean;
    include_valuation?: boolean;
  }): Promise<{
    download_url: string;
    expires_at: string;
    file_size: number;
  }> => {
    const response = await api.post('/inventory/export/inventory/', params);
    return response.data;
  },

  exportStockMovements: async (params: {
    format: 'csv' | 'excel';
    start_date: string;
    end_date: string;
    warehouse_id?: string;
    movement_type?: string;
  }): Promise<{
    download_url: string;
    expires_at: string;
    file_size: number;
  }> => {
    const response = await api.post('/inventory/export/movements/', params);
    return response.data;
  },
};
