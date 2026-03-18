import React, { useMemo } from 'react'
import { BarChart, Bar, XAxis, YAxis, CartesianGrid, Tooltip, Legend, ResponsiveContainer, PieChart, Pie, Cell } from 'recharts'
import { format, parseISO, startOfMonth, endOfMonth, eachMonthOfInterval, subMonths } from 'date-fns'

const COLORS = ['#3b82f6', '#10b981', '#f59e0b', '#ef4444', '#8b5cf6', '#ec4899', '#06b6d4']

export default function ExpenseChart({ expenses }) {
  const monthlyData = useMemo(() => {
    const last6Months = eachMonthOfInterval({
      start: subMonths(new Date(), 5),
      end: new Date(),
    })

    return last6Months.map((month) => {
      const monthExpenses = expenses.filter((exp) => {
        try {
          const expDate = parseISO(exp.date)
          return (
            exp.status === 'approved' &&
            expDate >= startOfMonth(month) &&
            expDate <= endOfMonth(month)
          )
        } catch {
          return false
        }
      })

      const total = monthExpenses.reduce((sum, exp) => sum + exp.amount, 0)

      return {
        month: format(month, 'MMM yyyy'),
        amount: total,
        count: monthExpenses.length,
      }
    })
  }, [expenses])

  const categoryData = useMemo(() => {
    const categories = {}
    expenses
      .filter((exp) => exp.status === 'approved')
      .forEach((exp) => {
        categories[exp.category] = (categories[exp.category] || 0) + exp.amount
      })

    return Object.entries(categories).map(([name, value]) => ({ name, value }))
  }, [expenses])

  return (
    <div className="glass-card p-6">
      <h2 className="text-xl font-black text-text-primary mb-6">Expense Analytics</h2>

      <div className="grid grid-cols-1 lg:grid-cols-2 gap-8">
        {/* Monthly Trend */}
        <div>
          <h3 className="text-lg font-semibold text-text-secondary mb-4">Monthly Expenses (Last 6 Months)</h3>
          <ResponsiveContainer width="100%" height={300}>
            <BarChart data={monthlyData}>
              <CartesianGrid strokeDasharray="3 3" />
              <XAxis dataKey="month" />
              <YAxis />
              <Tooltip
                formatter={(value) => `₹${value.toFixed(2)}`}
                contentStyle={{ backgroundColor: '#0b0f14', border: '1px solid #ffffff10', borderRadius: '12px' }}
              />
              <Bar dataKey="amount" fill="#06b6d4" radius={[8, 8, 0, 0]} />
            </BarChart>
          </ResponsiveContainer>
        </div>

        {/* Category Breakdown */}
        <div>
          <h3 className="text-lg font-semibold text-text-secondary mb-4">Expenses by Category</h3>
          <ResponsiveContainer width="100%" height={300}>
            <PieChart>
              <Pie
                data={categoryData}
                cx="50%"
                cy="50%"
                labelLine={false}
                label={({ name, percent }) => `${name} ${(percent * 100).toFixed(0)}%`}
                outerRadius={100}
                fill="#8884d8"
                dataKey="value"
              >
                {categoryData.map((entry, index) => (
                  <Cell key={`cell-${index}`} fill={COLORS[index % COLORS.length]} />
                ))}
              </Pie>
              <Tooltip formatter={(value) => `₹${value.toFixed(2)}`} />
            </PieChart>
          </ResponsiveContainer>
        </div>
      </div>
    </div>
  )
}
