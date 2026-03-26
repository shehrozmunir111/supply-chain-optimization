import { useState } from 'react'
import { useQuery, useMutation } from '@tanstack/react-query'
import { optimizationApi } from '../api/endpoints'

export default function Optimization() {
  const [objective, setObjective] = useState('balanced')

  const { data: suggestions } = useQuery({
    queryKey: ['optimization', 'transfers'],
    queryFn: optimizationApi.getTransferSuggestions,
  })

  const runMutation = useMutation({
    mutationFn: () => optimizationApi.run(objective),
  })

  const objectives = [
    { value: 'minimize_cost', label: 'Minimize Cost' },
    { value: 'minimize_stockouts', label: 'Minimize Stockouts' },
    { value: 'balanced', label: 'Balanced' },
  ]

  return (
    <div className="space-y-6">
      <h1 className="text-2xl font-bold text-gray-900">Optimization</h1>

      <div className="card">
        <h2 className="text-lg font-medium text-gray-900 mb-4">Run Optimization</h2>
        <div className="flex gap-4 items-center">
          <div>
            <label className="label">Optimization Objective</label>
            <select
              className="input w-64"
              value={objective}
              onChange={(e) => setObjective(e.target.value)}
            >
              {objectives.map((obj) => (
                <option key={obj.value} value={obj.value}>
                  {obj.label}
                </option>
              ))}
            </select>
          </div>
          <button
            className="btn-primary mt-6"
            onClick={() => runMutation.mutate()}
            disabled={runMutation.isPending}
          >
            {runMutation.isPending ? 'Running...' : 'Run Optimization'}
          </button>
        </div>
      </div>

      <div className="card">
        <h2 className="text-lg font-medium text-gray-900 mb-4">Transfer Suggestions</h2>
        {suggestions && suggestions.length > 0 ? (
          <div className="overflow-x-auto">
            <table className="min-w-full divide-y divide-gray-200">
              <thead>
                <tr>
                  <th className="px-6 py-3 text-left text-xs font-medium text-gray-500 uppercase">From Warehouse</th>
                  <th className="px-6 py-3 text-left text-xs font-medium text-gray-500 uppercase">To Warehouse</th>
                  <th className="px-6 py-3 text-left text-xs font-medium text-gray-500 uppercase">Product</th>
                  <th className="px-6 py-3 text-left text-xs font-medium text-gray-500 uppercase">Quantity</th>
                  <th className="px-6 py-3 text-left text-xs font-medium text-gray-500 uppercase">Priority</th>
                  <th className="px-6 py-3 text-left text-xs font-medium text-gray-500 uppercase">Actions</th>
                </tr>
              </thead>
              <tbody className="divide-y divide-gray-200">
                  {suggestions.map((suggestion, idx) => (
                  <tr key={idx}>
                    <td className="px-6 py-4 whitespace-nowrap text-sm text-gray-500">
                      {suggestion.from_warehouse_name}
                    </td>
                    <td className="px-6 py-4 whitespace-nowrap text-sm text-gray-500">
                      {suggestion.to_warehouse_name}
                    </td>
                    <td className="px-6 py-4 whitespace-nowrap text-sm text-gray-500">
                      {suggestion.product_name} ({suggestion.product_sku})
                    </td>
                    <td className="px-6 py-4 whitespace-nowrap text-sm text-gray-500">
                      {suggestion.quantity}
                    </td>
                    <td className="px-6 py-4 whitespace-nowrap">
                      <span className={`px-2 py-1 text-xs font-medium rounded-full ${
                        suggestion.priority >= 80 
                          ? 'bg-red-100 text-red-800' 
                          : 'bg-yellow-100 text-yellow-800'
                      }`}>
                        {suggestion.priority}
                      </span>
                    </td>
                    <td className="px-6 py-4 whitespace-nowrap text-sm">
                      <button className="text-primary-600 hover:text-primary-700">
                        Create Transfer
                      </button>
                    </td>
                  </tr>
                ))}
              </tbody>
            </table>
          </div>
        ) : (
          <p className="text-gray-500">No transfer suggestions available. Run optimization to generate recommendations.</p>
        )}
      </div>
    </div>
  )
}
