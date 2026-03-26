import apiClient from './client'
import { Product, Warehouse, InventoryWithDetails, Order, KPISummary, LowStockAlert, Forecast, DemandHistory, PaginatedResponse } from '../types'

export const productsApi = {
  list: async (params?: { page?: number; page_size?: number; search?: string; category?: string; status?: string }) => {
    const response = await apiClient.get<PaginatedResponse<Product>>('/products', { params })
    return response.data
  },

  get: async (id: number) => {
    const response = await apiClient.get<Product>(`/products/${id}`)
    return response.data
  },

  create: async (data: Partial<Product>) => {
    const response = await apiClient.post<Product>('/products', data)
    return response.data
  },

  update: async (id: number, data: Partial<Product>) => {
    const response = await apiClient.put<Product>(`/products/${id}`, data)
    return response.data
  },

  delete: async (id: number) => {
    await apiClient.delete(`/products/${id}`)
  },
}

export const warehousesApi = {
  list: async (params?: { search?: string; city?: string; is_active?: boolean }) => {
    const response = await apiClient.get<Warehouse[]>('/warehouses', { params })
    return response.data
  },

  get: async (id: number) => {
    const response = await apiClient.get<Warehouse>(`/warehouses/${id}`)
    return response.data
  },

  create: async (data: Partial<Warehouse>) => {
    const response = await apiClient.post<Warehouse>('/warehouses', data)
    return response.data
  },

  update: async (id: number, data: Partial<Warehouse>) => {
    const response = await apiClient.put<Warehouse>(`/warehouses/${id}`, data)
    return response.data
  },
}

export const inventoryApi = {
  list: async (params?: { warehouse_id?: number; product_id?: number; page?: number; page_size?: number }) => {
    const response = await apiClient.get<InventoryWithDetails[]>('/inventory', { params })
    return response.data
  },

  get: async (productId: number, warehouseId: number) => {
    const response = await apiClient.get<Inventory>(`/inventory/${productId}/${warehouseId}`)
    return response.data
  },

  update: async (productId: number, warehouseId: number, data: Partial<Inventory>) => {
    const response = await apiClient.put<Inventory>(`/inventory/${productId}/${warehouseId}`, data)
    return response.data
  },

  getLowStock: async () => {
    const response = await apiClient.get<LowStockAlert[]>('/inventory/low-stock')
    return response.data
  },
}

export const ordersApi = {
  list: async (params?: { status?: string; order_type?: string; page?: number; page_size?: number }) => {
    const response = await apiClient.get<PaginatedResponse<Order>>('/orders', { params })
    return response.data
  },

  get: async (id: number) => {
    const response = await apiClient.get<Order>(`/orders/${id}`)
    return response.data
  },

  create: async (data: Partial<Order>) => {
    const response = await apiClient.post<Order>('/orders', data)
    return response.data
  },

  update: async (id: number, data: Partial<Order>) => {
    const response = await apiClient.put<Order>(`/orders/${id}`, data)
    return response.data
  },

  approve: async (id: number) => {
    const response = await apiClient.post<Order>(`/orders/${id}/approve`)
    return response.data
  },

  execute: async (id: number) => {
    const response = await apiClient.post<Order>(`/orders/${id}/execute`)
    return response.data
  },
}

export const dashboardApi = {
  getKPIs: async () => {
    const response = await apiClient.get<KPISummary>('/dashboard/kpis')
    return response.data
  },

  getAlerts: async () => {
    const response = await apiClient.get<LowStockAlert[]>('/dashboard/alerts')
    return response.data
  },
}

export const forecastingApi = {
  getHistory: async (params?: { product_id?: number; warehouse_id?: number; start_date?: string; end_date?: string }) => {
    const response = await apiClient.get<DemandHistory[]>('/forecasting/history', { params })
    return response.data
  },

  getPredictions: async (params?: { product_id?: number; warehouse_id?: number; horizon_days?: number }) => {
    const response = await apiClient.get<Forecast[]>('/forecasting/predictions', { params })
    return response.data
  },

  train: async (productId: number, warehouseId?: number) => {
    const response = await apiClient.post('/forecasting/train', null, { params: { product_id: productId, warehouse_id: warehouseId } })
    return response.data
  },

  getModels: async () => {
    const response = await apiClient.get<{ models: Array<{ name: string; type: string; description: string }> }>('/forecasting/models')
    return response.data
  },
}

export const optimizationApi = {
  run: async (objective: string = 'balanced') => {
    const response = await apiClient.post('/optimization/run', null, { params: { objective } })
    return response.data
  },

  getTransferSuggestions: async () => {
    const response = await apiClient.get('/optimization/transfer-suggestions')
    return response.data
  },
}
