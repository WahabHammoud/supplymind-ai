export interface Product {
  id: string;
  name: string;
  description?: string;
  sku: string;
  category_id?: string;
  supplier_id?: string;
  price: number;
  cost: number;
  weight: number;
  dimensions?: Record<string, any>;
  attributes?: Record<string, any>;
  is_active: boolean;
}

export interface ProductCategory {
  id: string;
  name: string;
  description?: string;
  parent_category_id?: string;
}

export interface Supplier {
  id: string;
  name: string;
  contact_person?: string;
  email?: string;
  phone?: string;
  address?: string;
  website?: string;
  is_active: boolean;
}

export interface Warehouse {
  id: string;
  name: string;
  location?: string;
  manager_name?: string;
  manager_email?: string;
  phone?: string;
  is_active: boolean;
}

export interface InventoryItem {
  id: string;
  product_id: string;
  product_name?: string;
  product_sku?: string;
  warehouse_id: string;
  warehouse_name?: string;
  quantity: number;
  minimum_stock_level: number;
  maximum_stock_level: number;
  reorder_point: number;
  location_in_warehouse?: string;
  is_tracked: boolean;
}

export interface StockAlert {
  id: string;
  inventory_item_id: string;
  alert_type: string;
  message: string;
  threshold_value?: number;
  is_resolved: boolean;
  resolved_at?: string;
}

export interface StockMovement {
  id: string;
  inventory_item_id: string;
  movement_type: string;
  quantity: number;
  reason?: string;
  reference_number?: string;
  previous_quantity?: number;
  new_quantity?: number;
  created_by?: string;
}

export interface ProductVariant {
  id: string;
  product_id: string;
  product_name?: string;
  variant_name: string;
  sku: string;
  price: number;
  cost: number;
  weight: number;
  dimensions?: Record<string, any>;
  attributes?: Record<string, any>;
  is_active: boolean;
}

export interface RiskEvent {
  id: string;
  title: string;
  description?: string;
  risk_type: 'SUPPLIER' | 'DEMAND' | 'LOGISTICS' | 'FINANCIAL' | 'COMPLIANCE' | 'OPERATIONAL' | 'ENVIRONMENTAL';
  severity: 'LOW' | 'MEDIUM' | 'HIGH' | 'CRITICAL';
  status: 'OPEN' | 'INVESTIGATING' | 'MITIGATING' | 'RESOLVED' | 'CLOSED';
  probability: number;
  impact_score: number;
  risk_score: number;
  supplier_id?: string;
  order_id?: string;
  product_id?: string;
  detected_at?: string;
  metadata?: Record<string, any>;
}

export interface RiskMitigation {
  id: string;
  risk_event_id: string;
  action_type: 'PREVENTIVE' | 'CORRECTIVE' | 'DETECTIVE' | 'COMPENSATING';
  title: string;
  description?: string;
  status: 'PLANNED' | 'IN_PROGRESS' | 'COMPLETED' | 'CANCELLED' | 'ON_HOLD';
  assigned_to?: string;
  due_date?: string;
  completed_date?: string;
  estimated_cost?: number;
  actual_cost?: number;
  effectiveness_score?: number;
  metadata?: Record<string, any>;
}

export interface AnomalyDetection {
  id: string;
  anomaly_type: string;
  confidence_level: 'LOW' | 'MEDIUM' | 'HIGH' | 'VERY_HIGH';
  confidence_score: number;
  entity_type: string;
  entity_id: string;
  feature_name: string;
  actual_value: number;
  expected_value: number;
  deviation_percentage: number;
  detected_at?: string;
  period_start: string;
  period_end: string;
  is_investigated: boolean;
  investigation_notes?: string;
  is_false_positive: boolean;
  metadata?: Record<string, any>;
}

export interface SupplierKPI {
  id: string;
  supplier_id: string;
  kpi_type: string;
  value: number;
  target_value?: number;
  unit: string;
  period_start: string;
  period_end: string;
  performance_ratio?: number;
  trend?: string;
  metadata?: Record<string, any>;
}

export interface ApiResponse<T> {
  data: T;
  message?: string;
  status: number;
}

export interface PaginatedResponse<T> {
  count: number;
  next?: string;
  previous?: string;
  results: T[];
}
