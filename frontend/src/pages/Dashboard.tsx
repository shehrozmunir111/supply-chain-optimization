import { useQuery } from '@tanstack/react-query'
import { dashboardApi } from '../api/endpoints'
import { Link } from 'react-router-dom'

export default function Dashboard() {
  const { data: kpis, isLoading: kpisLoading } = useQuery({
    queryKey: ['dashboard', 'kpis'],
    queryFn: dashboardApi.getKPIs,
  })

  const { data: alerts, isLoading: alertsLoading } = useQuery({
    queryKey: ['dashboard', 'alerts'],
    queryFn: dashboardApi.getAlerts,
  })

  if (kpisLoading || alertsLoading) {
    return <div className="p-8 text-center text-gray-500">Loading...</div>
  }

  return (
    <div className="space-y-6">
      <h1 className="text-2xl font-bold text-gray-900">Dashboard</h1>

      <div className="grid grid-cols-1 md:grid-cols-4 gap-6">
        <div className="card">
          <p className="text-sm font-medium text-gray-500">Low Stock Alerts</p>
          <p className="mt-2 text-3xl font-semibold text-red-600">
            {kpis?.low_stock_alerts ?? 0}
          </p>
          <Link to="/inventory?filter=low-stock" className="mt-2 text-sm text-primary-600 hover:text-primary-700">
            View alerts →
          </Link>
        </div>

        <div className="card">
          <p className="text-sm font-medium text-gray-500">Pending Orders</p>
          <p className="mt-2 text-3xl font-semibold text-yellow-600">
            {kpis?.pending_orders ?? 0}
          </p>
          <Link to="/orders?status=pending" className="mt-2 text-sm text-primary-600 hover:text-primary-700">
            View orders →
          </Link>
        </div>

        <div className="card">
          <p className="text-sm font-medium text-gray-500">Priority Actions</p>
          <p className="mt-2 text-3xl font-semibold text-orange-600">
            {kpis?.priority_actions ?? 0}
          </p>
        </div>

        <div className="card">
          <p className="text-sm font-medium text-gray-500">Total Inventory Value</p>
          <p className="mt-2 text-3xl font-semibold text-green-600">
            ${(kpis?.total_inventory_value ?? 0).toLocaleString()}
          </p>
        </div>
      </div>

      <div className="card">
        <h2 className="text-lg font-medium text-gray-900 mb-4">Active Alerts</h2>
        {alerts && alerts.length > 0 ? (
          <div className="overflow-x-auto">
            <table className="min-w-full divide-y divide-gray-200">
              <thead>
                <tr>
                  <th className="px-6 py-3 text-left text-xs font-medium text-gray-500 uppercase">Product</th>
                  <th className="px-6 py-3 text-left text-xs font-medium text-gray-500 uppercase">Warehouse</th>
                  <th className="px-6 py-3 text-left text-xs font-medium text-gray-500 uppercase">Current Qty</th>
                  <th className="px-6 py-3 text-left text-xs font-medium text-gray-500 uppercase">Reorder Point</th>
                  <th className="px-6 py-3 text-left text-xs font-medium text-gray-500 uppercase">Days Left</th>
                  <th className="px-6 py-3 text-left text-xs font-medium text-gray-500 uppercase">Status</th>
                </tr>
              </thead>
              <tbody className="divide-y divide-gray-200">
                {alerts.slice(0, 10).map((alert) => (
                  <tr key={alert.id}>
                    <td className="px-6 py-4 whitespace-nowrap text-sm text-gray-900">
                      {alert.product_name} ({alert.product_sku})
                    </td>
                    <td className="px-6 py-4 whitespace-nowrap text-sm text-gray-500">
                      {alert.warehouse_code}
                    </td>
                    <td className="px-6 py-4 whitespace-nowrap text-sm text-gray-500">
                      {alert.current_quantity}
                    </td>
                    <td className="px-6 py-4 whitespace-nowrap text-sm text-gray-500">
                      {alert.reorder_point}
                    </td>
                    <td className="px-6 py-4 whitespace-nowrap text-sm text-gray-500">
                      {alert.days_until_stockout}
                    </td>
                    <td className="px-6 py-4 whitespace-nowrap">
                      <span className={`px-2 py-1 text-xs font-medium rounded-full ${
                        alert.alert_type === 'critical' 
                          ? 'bg-red-100 text-red-800' 
                          : 'bg-yellow-100 text-yellow-800'
                      }`}>
                        {alert.alert_type}
                      </span>
                    </td>
                  </tr>
                ))}
              </tbody>
            </table>
          </div>
        ) : (
          <p className="text-gray-500">No active alerts</p>
        )}
      </div>
    </div>
  )
}
