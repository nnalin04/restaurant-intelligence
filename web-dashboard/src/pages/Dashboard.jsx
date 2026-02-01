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
    <div className="min-h-screen bg-gray-50">
      {/* Header */}
      <div className="bg-white shadow-sm border-b">
        <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8 py-4">
          <div className="flex justify-between items-center">
            <div>
              <h1 className="text-2xl font-bold text-gray-900">AI Restaurant Intelligence</h1>
              <p className="text-sm text-gray-600">Welcome, {user?.name} ({user?.role})</p>
            </div>
            <div className="flex gap-3">
              <button
                onClick={() => setShowAI(!showAI)}
                className="flex items-center gap-2 px-4 py-2 bg-blue-600 text-white rounded-lg hover:bg-blue-700 transition"
              >
                <MessageSquare size={20} />
                AI Agent
              </button>
              <button
                onClick={logout}
                className="flex items-center gap-2 px-4 py-2 bg-red-600 text-white rounded-lg hover:bg-red-700 transition"
              >
                <LogOut size={20} />
                Logout
              </button>
            </div>
          </div>
        </div>
      </div>

      {/* Main Content */}
      <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8 py-8">
        {loading ? (
          <div className="flex justify-center items-center h-64">
            <div className="animate-spin rounded-full h-12 w-12 border-b-2 border-blue-600"></div>
          </div>
        ) : (
          <div className="grid grid-cols-1 lg:grid-cols-3 gap-6">
            {/* Main Dashboard */}
            <div className="lg:col-span-2 space-y-6">
              <DashboardStats data={dashboardData} />
              <ExpenseChart expenses={expenses} />
              <RecentExpenses expenses={expenses.slice(0, 10)} />
            </div>

            {/* AI Agent Sidebar */}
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
    </div>
  )
}
