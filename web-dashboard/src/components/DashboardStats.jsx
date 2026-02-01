import React from 'react'
import { TrendingUp, TrendingDown, DollarSign, FileText, Clock } from 'lucide-react'

export default function DashboardStats({ data }) {
  if (!data) return null

  const stats = [
    {
      label: 'Total Expenses',
      value: `₹${data.total_expenses.toFixed(2)}`,
      icon: DollarSign,
      color: 'blue',
      trend: 'up',
    },
    {
      label: 'Approved Count',
      value: data.expense_count,
      icon: FileText,
      color: 'green',
      trend: 'up',
    },
    {
      label: 'Pending Review',
      value: data.pending_count,
      icon: Clock,
      color: 'yellow',
      trend: data.pending_count > 5 ? 'down' : 'neutral',
    },
  ]

  return (
    <div className="grid grid-cols-1 md:grid-cols-3 gap-6">
      {stats.map((stat, index) => {
        const Icon = stat.icon
        const TrendIcon = stat.trend === 'up' ? TrendingUp : stat.trend === 'down' ? TrendingDown : null

        return (
          <div key={index} className="bg-white rounded-xl shadow-sm p-6 border border-gray-200">
            <div className="flex items-center justify-between">
              <div>
                <p className="text-sm text-gray-600 mb-1">{stat.label}</p>
                <p className="text-3xl font-bold text-gray-900">{stat.value}</p>
              </div>
              <div className={`p-3 bg-${stat.color}-100 rounded-lg`}>
                <Icon className={`text-${stat.color}-600`} size={24} />
              </div>
            </div>
            {TrendIcon && (
              <div className="flex items-center mt-4 text-sm">
                <TrendIcon
                  size={16}
                  className={stat.trend === 'up' ? 'text-green-600' : 'text-red-600'}
                />
                <span className={stat.trend === 'up' ? 'text-green-600' : 'text-red-600'}>
                  {stat.trend === 'up' ? 'Increasing' : 'Needs attention'}
                </span>
              </div>
            )}
          </div>
        )
      })}
    </div>
  )
}
