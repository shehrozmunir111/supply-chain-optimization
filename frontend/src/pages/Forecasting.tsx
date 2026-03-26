import { useQuery } from '@tanstack/react-query'
import { forecastingApi } from '../api/endpoints'
import { LineChart, Line, XAxis, YAxis, CartesianGrid, Tooltip, Legend, ResponsiveContainer } from 'recharts'

export default function Forecasting() {
  const { data: models } = useQuery({
    queryKey: ['forecasting', 'models'],
    queryFn: forecastingApi.getModels,
  })

  const { data: predictions, isLoading: predictionsLoading } = useQuery({
    queryKey: ['forecasting', 'predictions'],
    queryFn: () => forecastingApi.getPredictions({ horizon_days: 30 }),
  })

  const { data: history, isLoading: historyLoading } = useQuery({
    queryKey: ['forecasting', 'history'],
    queryFn: () => forecastingApi.getHistory(),
  })

  if (predictionsLoading || historyLoading) {
    return <div className="p-8 text-center text-gray-500">Loading...</div>
  }

  const chartData = [
    ...(history?.slice(0, 30).map(h => ({
      date: new Date(h.date).toLocaleDateString(),
      quantity: h.quantity,
      type: 'actual',
    })) || []),
    ...(predictions?.slice(0, 30).map(p => ({
      date: new Date(p.forecast_date).toLocaleDateString(),
      quantity: p.predicted_quantity,
      lower: p.confidence_lower,
      upper: p.confidence_upper,
      type: 'forecast',
    })) || []),
  ]

  return (
    <div className="space-y-6">
      <h1 className="text-2xl font-bold text-gray-900">Demand Forecasting</h1>

      <div className="grid grid-cols-1 md:grid-cols-4 gap-6">
        {models?.models.map((model) => (
          <div key={model.type} className="card">
            <h3 className="font-medium text-gray-900">{model.name}</h3>
            <p className="mt-1 text-sm text-gray-500">{model.description}</p>
            <button className="mt-3 text-sm text-primary-600 hover:text-primary-700">
              Train Model →
            </button>
          </div>
        ))}
      </div>

      <div className="card">
        <h2 className="text-lg font-medium text-gray-900 mb-4">Demand Forecast</h2>
        <div className="h-96">
          <ResponsiveContainer width="100%" height="100%">
            <LineChart data={chartData}>
              <CartesianGrid strokeDasharray="3 3" />
              <XAxis dataKey="date" />
              <YAxis />
              <Tooltip />
              <Legend />
              <Line
                type="monotone"
                dataKey="quantity"
                stroke="#0ea5e9"
                strokeWidth={2}
                name="Quantity"
              />
              {chartData.some(d => d.type === 'forecast') && (
                <>
                  <Line
                    type="monotone"
                    dataKey="upper"
                    stroke="#22c55e"
                    strokeDasharray="5 5"
                    strokeWidth={1}
                    name="Upper Bound"
                  />
                  <Line
                    type="monotone"
                    dataKey="lower"
                    stroke="#22c55e"
                    strokeDasharray="5 5"
                    strokeWidth={1}
                    name="Lower Bound"
                  />
                </>
              )}
            </LineChart>
          </ResponsiveContainer>
        </div>
        <p className="mt-4 text-sm text-gray-500">
          Solid line shows historical data, dashed lines show forecast with confidence intervals.
        </p>
      </div>
    </div>
  )
}
