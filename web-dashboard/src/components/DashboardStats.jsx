import React from 'react'
import { TrendingUp, TrendingDown, DollarSign, FileText, Clock } from 'lucide-react'

export default function DashboardStats({ data }) {
  if (!data) return null

  const colorMap = {
    blue: { bg: 'bg-accent-primary/20', text: 'text-accent-primary' },
    green: { bg: 'bg-success/20', text: 'text-success' },
    yellow: { bg: 'bg-warning/20', text: 'text-warning' },
  }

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
        const colors = colorMap[stat.color] || colorMap.blue

        return (
          <div key={index} className="glass-card p-6">
            <div className="flex items-center justify-between">
              <div>
                <p className="text-sm text-text-muted mb-1">{stat.label}</p>
                <p className="text-3xl font-black text-text-primary">{stat.value}</p>
              </div>
              <div className={`p-3 rounded-lg ${colors.bg}`}>
                <Icon className={colors.text} size={24} />
              </div>
            </div>
            {TrendIcon && (
              <div className="flex items-center mt-4 text-sm">
                <TrendIcon
                  size={16}
                  className={stat.trend === 'up' ? 'text-success' : 'text-error'}
                />
                <span className={stat.trend === 'up' ? 'text-success' : 'text-error'}>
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
