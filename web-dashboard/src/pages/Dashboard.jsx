import React, { useState, useEffect } from 'react'
import { useAuth } from '../context/AuthContext'
import AIAgentChat from '../components/AIAgentChat'
import DashboardStats from '../components/DashboardStats'
import ExpenseChart from '../components/ExpenseChart'
import RecentExpenses from '../components/RecentExpenses'
import axios from 'axios'
import { LogOut, BarChart3, MessageSquare } from 'lucide-react'

const API_URL = import.meta.env.VITE_API_URL || 'http://localhost:8001'

export default function Dashboard() {
  const { user, logout } = useAuth()
  const [showAI, setShowAI] = useState(false)
  const [dashboardData, setDashboardData] = useState(null)
  const [expenses, setExpenses] = useState([])
  const [loading, setLoading] = useState(true)

  useEffect(() => {
    fetchDashboardData()
  }, [])

  const fetchDashboardData = async () => {
    try {
      const [summaryRes, expensesRes] = await Promise.all([
        axios.get(`${API_URL}/api/dashboard/summary`),
        axios.get(`${API_URL}/api/expenses`),
      ])
      setDashboardData(summaryRes.data)
      setExpenses(expensesRes.data)
    } catch (error) {
      console.error('Error fetching dashboard data:', error)
    } finally {
      setLoading(false)
    }
  }

  return (
    <div className="space-y-6">
      <div className="glass-card p-6 flex flex-col md:flex-row justify-between items-start md:items-center gap-4">
        <div>
          <h1 className="text-2xl font-black text-text-primary">AI Restaurant Intelligence</h1>
          <p className="text-sm text-text-muted">Welcome, {user?.name} ({user?.role})</p>
        </div>
        <div className="flex gap-3">
          <button
            onClick={() => setShowAI(!showAI)}
            className="btn btn-primary"
          >
            <MessageSquare size={18} />
            AI Agent
          </button>
          <button
            onClick={logout}
            className="btn bg-error text-white hover:bg-error/90"
          >
            <LogOut size={18} />
            Logout
          </button>
        </div>
      </div>

      {loading ? (
        <div className="flex justify-center items-center h-64">
          <div className="animate-spin rounded-full h-12 w-12 border-b-2 border-accent-primary"></div>
        </div>
      ) : (
        <div className="grid grid-cols-1 lg:grid-cols-3 gap-6">
          <div className="lg:col-span-2 space-y-6">
            <DashboardStats data={dashboardData} />
            <ExpenseChart expenses={expenses} />
            <RecentExpenses expenses={expenses.slice(0, 10)} />
          </div>

          {showAI && (
            <div className="lg:col-span-1">
              <AIAgentChat
                dashboardData={dashboardData}
                expenses={expenses}
              />
            </div>
          )}
        </div>
      )}
    </div>
  )
}
