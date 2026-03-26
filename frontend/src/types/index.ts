export interface User {
  id: number
  email: string
  username: string
  full_name: string | null
  role: string
  is_active: boolean
}

export interface Product {
  id: number
  sku: string
  name: string
  description: string | null
  category: string
  status: string
  unit_of_measure: string
  weight_kg: number | null
  dimensions_cm: string | null
  standard_cost: number | null
  standard_price: number | null
  lead_time_days: number
  min_order_quantity: number
  safety_stock_days: number
  preferred_supplier_id: number | null
  is_tracked: boolean
  is_perishable: boolean
  shelf_life_days: number | null
  created_at: string
  updated_at: string | null
}

export interface Warehouse {
  id: number
  code: string
  name: string
  description: string | null
  warehouse_type: string
  address_line1: string | null
  address_line2: string | null
  city: string | null
  state: string | null
  country: string
  postal_code: string | null
  latitude: number | null
  longitude: number | null
  capacity_cubic_meters: number | null
  capacity_weight_kg: number | null
  current_utilization: number
  is_active: boolean
  is_transfer_enabled: boolean
  contact_name: string | null
  contact_phone: string | null
  contact_email: string | null
  operating_hours: string | null
  created_at: string
  updated_at: string | null
}

export interface Inventory {
  id: number
  product_id: number
  warehouse_id: number
  quantity_on_hand: number
  quantity_reserved: number
  quantity_available: number
  quantity_on_order: number
  reorder_point: number
  reorder_quantity: number
  safety_stock: number
  max_stock: number | null
  average_daily_usage: number
  average_lead_time_days: number
  status: string
  bin_location: string | null
  aisle: string | null
  shelf: string | null
  last_replenishment_date: string | null
  last_count_date: string | null
  created_at: string
  updated_at: string | null
}

export interface InventoryWithDetails extends Inventory {
  product_name: string
  product_sku: string
  warehouse_code: string
  warehouse_name: string
}

export interface Order {
  id: number
  order_type: string
  status: string
  supplier_id: number | null
  source_warehouse_id: number | null
  target_warehouse_id: number
  expected_date: string | null
  actual_date: string | null
  notes: string | null
  created_by: number
  created_at: string
  updated_at: string | null
}

export interface KPISummary {
  low_stock_alerts: number
  pending_orders: number
  priority_actions: number
  total_inventory_value: number
}

export interface LowStockAlert {
  id: number
  product_id: number
  warehouse_id: number
  product_name: string
  product_sku: string
  warehouse_code: string
  current_quantity: number
  reorder_point: number
  days_until_stockout: number
  alert_type: string
}

export interface Forecast {
  id: number
  product_id: number
  warehouse_id: number
  forecast_date: string
  horizon_days: number
  predicted_quantity: number
  confidence_lower: number | null
  confidence_upper: number | null
  model_type: string
  created_at: string
}

export interface DemandHistory {
  id: number
  product_id: number
  warehouse_id: number
  date: string
  quantity: number
  created_at: string
}

export interface PaginatedResponse<T> {
  items: T[]
  total: number
  page: number
  page_size: number
  pages: number
}

export interface TransferSuggestion {
  from_warehouse_id: number
  to_warehouse_id: number
  from_warehouse_name: string
  to_warehouse_name: string
  product_id: number
  product_name: string
  product_sku: string
  quantity: number
  estimated_cost: number
  priority: number
}
