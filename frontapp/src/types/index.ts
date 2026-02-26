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

// Order Management Types
export interface OrderLineItem {
  id: string;
  product_id: string;
  product_name?: string;
  product_sku?: string;
  quantity: number;
  unit_price: number;
  total_price: number;
  discount?: number;
  notes?: string;
}

export interface PurchaseOrder {
  id: string;
  order_number: string;
  supplier_id: string;
  supplier_name?: string;
  status: 'DRAFT' | 'PENDING' | 'APPROVED' | 'RECEIVED' | 'CANCELLED';
  order_date: string;
  expected_delivery_date?: string;
  actual_delivery_date?: string;
  total_amount: number;
  tax_amount?: number;
  shipping_cost?: number;
  discount_amount?: number;
  final_amount: number;
  items: OrderLineItem[];
  notes?: string;
  created_by?: string;
  approved_by?: string;
  approved_at?: string;
  received_by?: string;
  received_at?: string;
  metadata?: Record<string, any>;
}

export interface SalesOrder {
  id: string;
  order_number: string;
  customer_id: string;
  customer_name?: string;
  customer_email?: string;
  status: 'DRAFT' | 'CONFIRMED' | 'PROCESSING' | 'SHIPPED' | 'DELIVERED' | 'CANCELLED';
  order_date: string;
  shipping_address?: string;
  billing_address?: string;
  total_amount: number;
  tax_amount?: number;
  shipping_cost?: number;
  discount_amount?: number;
  final_amount: number;
  items: OrderLineItem[];
  notes?: string;
  created_by?: string;
  confirmed_by?: string;
  confirmed_at?: string;
  shipped_by?: string;
  shipped_at?: string;
  delivered_by?: string;
  delivered_at?: string;
  tracking_number?: string;
  metadata?: Record<string, any>;
}

// AI and Analytics Types
export interface DemandForecast {
  id: string;
  product_id: string;
  product_name?: string;
  forecast_period: string;
  predicted_demand: number;
  confidence_score: number;
  factors: string[];
  created_at: string;
  metadata?: Record<string, any>;
}

export interface RiskAssessment {
  id: string;
  risk_type: 'SUPPLIER' | 'DEMAND' | 'LOGISTICS' | 'FINANCIAL' | 'COMPLIANCE' | 'OPERATIONAL' | 'ENVIRONMENTAL';
  severity: 'LOW' | 'MEDIUM' | 'HIGH' | 'CRITICAL';
  probability: number;
  impact_score: number;
  risk_score: number;
  description: string;
  mitigation_suggestions?: string[];
  affected_entities: string[];
  created_at: string;
  metadata?: Record<string, any>;
}

export interface AICopilotMessage {
  id: string;
  role: 'user' | 'assistant';
  content: string;
  timestamp: string;
  context?: string;
  suggestions?: string[];
}

export interface DashboardAnalytics {
  total_products: number;
  total_suppliers: number;
  total_warehouses: number;
  low_stock_items: number;
  active_risks: number;
  pending_orders: number;
  total_inventory_value: number;
  monthly_revenue: number;
  top_products: Array<{
    product_id: string;
    product_name: string;
    quantity_sold: number;
    revenue: number;
  }>;
  recent_activities: Array<{
    type: string;
    description: string;
    timestamp: string;
    entity_id?: string;
  }>;
}

// Enhanced Types with Additional Fields
export interface Product {
  id: string;
  name: string;
  description?: string;
  sku: string;
  category_id?: string;
  category_name?: string;
  supplier_id?: string;
  supplier_name?: string;
  price: number;
  cost: number;
  weight: number;
  dimensions?: Record<string, any>;
  attributes?: Record<string, any>;
  is_active: boolean;
  created_at?: string;
  updated_at?: string;
  tags?: string[];
  images?: string[];
  variants?: ProductVariant[];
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
  rating?: number;
  lead_time_days?: number;
  payment_terms?: string;
  certifications?: string[];
  created_at?: string;
  updated_at?: string;
  metadata?: Record<string, any>;
}

export interface Warehouse {
  id: string;
  name: string;
  location?: string;
  manager_name?: string;
  manager_email?: string;
  phone?: string;
  is_active: boolean;
  capacity?: number;
  current_utilization?: number;
  temperature_controlled?: boolean;
  security_level?: string;
  created_at?: string;
  updated_at?: string;
  metadata?: Record<string, any>;
}
