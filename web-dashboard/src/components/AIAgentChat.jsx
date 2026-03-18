import React, { useState, useEffect, useRef } from 'react'
import axios from 'axios'
import { Send, Bot, User, Sparkles } from 'lucide-react'

const API_URL = import.meta.env.VITE_API_URL || 'http://localhost:8001'

export default function AIAgentChat({ dashboardData, expenses }) {
  const [messages, setMessages] = useState([])
  const [input, setInput] = useState('')
  const [loading, setLoading] = useState(false)
  const [providers, setProviders] = useState([])
  const [selectedProvider, setSelectedProvider] = useState('auto')
  const messagesEndRef = useRef(null)

  useEffect(() => {
    generateInitialInsights()
  }, [dashboardData, expenses])

  useEffect(() => {
    const storedProvider = window.localStorage.getItem('ai_provider')
    if (storedProvider) {
      setSelectedProvider(storedProvider)
    }
    axios.get(`${API_URL}/api/ai/providers`)
      .then((res) => {
        setProviders(res.data.providers || [])
      })
      .catch(() => setProviders([]))
  }, [])

  useEffect(() => {
    messagesEndRef.current?.scrollIntoView({ behavior: 'smooth' })
  }, [messages])

  const generateInitialInsights = () => {
    if (!dashboardData || !expenses.length) return

    const insights = analyzeRestaurantData(dashboardData, expenses)

    setMessages([
      {
        role: 'assistant',
        content: `Hello! I'm your AI Restaurant Intelligence Assistant. I've analyzed your data and here are my key insights:\n\n${insights}`,
        timestamp: new Date(),
      },
    ])
  }

  const analyzeRestaurantData = (data, expenseList) => {
    const totalExpenses = data.total_expenses
    const categoryBreakdown = data.categories_breakdown || []

    let insights = ''

    insights += `📊 **Financial Overview:**\n`
    insights += `- Total Approved Expenses: ₹${totalExpenses.toFixed(2)}\n`
    insights += `- Number of Transactions: ${data.expense_count}\n`
    insights += `- Pending Approvals: ${data.pending_count}\n\n`

    if (categoryBreakdown.length > 0) {
      const topCategory = categoryBreakdown.reduce((max, cat) =>
        cat.value > max.value ? cat : max
      )
      const topCategoryPercent = ((topCategory.value / totalExpenses) * 100).toFixed(1)

      insights += `💰 **Category Analysis:**\n`
      insights += `- Highest Spending: ${topCategory.name} (₹${topCategory.value.toFixed(2)} - ${topCategoryPercent}%)\n`

      categoryBreakdown.forEach((cat) => {
        const percent = ((cat.value / totalExpenses) * 100).toFixed(1)
        insights += `- ${cat.name}: ₹${cat.value.toFixed(2)} (${percent}%)\n`
      })
      insights += `\n`
    }

    insights += `✅ **What You're Doing Well:**\n`
    if (data.pending_count <= 3) {
      insights += `- Excellent expense approval workflow - only ${data.pending_count} pending items\n`
    }
    if (categoryBreakdown.find((c) => c.name === 'Staff')) {
      insights += `- Good investment in staff - essential for quality service\n`
    }
    insights += `- Systematic expense tracking with ${data.expense_count} recorded transactions\n\n`

    insights += `⚠️ **Areas for Improvement:**\n`
    if (data.pending_count > 5) {
      insights += `- ${data.pending_count} expenses pending approval - review backlog\n`
    }

    const foodCategory = categoryBreakdown.find((c) => c.name === 'Food')
    if (foodCategory && (foodCategory.value / totalExpenses) > 0.5) {
      insights += `- Food costs are ${((foodCategory.value / totalExpenses) * 100).toFixed(1)}% of total - consider negotiating with suppliers\n`
    }

    const utilityCategory = categoryBreakdown.find((c) => c.name === 'Utilities')
    if (utilityCategory && (utilityCategory.value / totalExpenses) > 0.15) {
      insights += `- Utility costs seem high - review energy efficiency measures\n`
    }

    insights += `\n💡 **Recommendations:**\n`
    insights += `- Track daily expenses to identify seasonal trends\n`
    insights += `- Set category budgets to control spending\n`
    insights += `- Review vendor contracts for better rates\n`
    insights += `- Consider bulk purchasing for frequently used items\n`

    return insights
  }

  const handleSend = async () => {
    if (!input.trim()) return

    const userMessage = {
      role: 'user',
      content: input,
      timestamp: new Date(),
    }

    setMessages((prev) => [...prev, userMessage])
    setInput('')
    setLoading(true)

    try {
      const context = {
        total_expenses: dashboardData?.total_expenses || 0,
        expense_count: dashboardData?.expense_count || 0,
        pending_count: dashboardData?.pending_count || 0,
        categories: dashboardData?.categories_breakdown || [],
        recent_expenses: expenses.slice(0, 5),
      }

      const payload = {
        message: input,
        context,
      }
      if (selectedProvider && selectedProvider !== 'auto') {
        payload.provider = selectedProvider
      }

      const response = await axios.post(`${API_URL}/api/ai/chat`, payload)

      const aiMessage = {
        role: 'assistant',
        content: response.data.response || 'I analyzed your request. How else can I help?',
        timestamp: new Date(),
      }

      setMessages((prev) => [...prev, aiMessage])
    } catch (error) {
      const aiMessage = {
        role: 'assistant',
        content: 'I ran into an issue reaching the AI service. Please try again in a moment.',
        timestamp: new Date(),
      }

      setMessages((prev) => [...prev, aiMessage])
    } finally {
      setLoading(false)
    }
  }

  return (
    <div className="glass-card flex flex-col h-[600px] overflow-hidden">
      <div className="bg-gradient-to-r from-accent-primary/90 to-accent-secondary/80 p-4">
        <div className="flex items-center gap-3">
          <div className="bg-white/20 p-2 rounded-lg">
            <Sparkles className="text-white" size={22} />
          </div>
          <div>
            <h3 className="text-white font-bold text-lg">AI Restaurant Advisor</h3>
            <p className="text-white/80 text-sm">Smart insights & recommendations</p>
          </div>
        </div>
        <div className="mt-3">
          <label className="text-xs text-white/80">Model</label>
          <select
            value={selectedProvider}
            onChange={(e) => {
              setSelectedProvider(e.target.value)
              window.localStorage.setItem('ai_provider', e.target.value)
            }}
            className="mt-1 w-full rounded-lg bg-white/15 text-white px-3 py-2 text-sm border border-white/20 focus:outline-none"
          >
            <option value="auto">Auto (Default)</option>
            {providers.map((provider) => (
              <option key={provider} value={provider}>
                {provider === 'openai' ? 'OpenAI' : provider === 'gemini' ? 'Gemini' : provider}
              </option>
            ))}
          </select>
        </div>
      </div>

      <div className="flex-1 overflow-y-auto p-4 space-y-4">
        {messages.map((message, index) => (
          <div
            key={index}
            className={`flex ${message.role === 'user' ? 'justify-end' : 'justify-start'}`}
          >
            <div
              className={`flex gap-3 max-w-[85%] ${
                message.role === 'user' ? 'flex-row-reverse' : 'flex-row'
              }`}
            >
              <div
                className={`flex-shrink-0 w-8 h-8 rounded-full flex items-center justify-center ${
                  message.role === 'user'
                    ? 'bg-accent-primary'
                    : 'bg-gradient-to-br from-accent-secondary to-accent-primary'
                }`}
              >
                {message.role === 'user' ? (
                  <User size={16} className="text-white" />
                ) : (
                  <Bot size={16} className="text-white" />
                )}
              </div>
              <div
                className={`rounded-2xl px-4 py-3 ${
                  message.role === 'user'
                    ? 'bg-accent-primary text-white'
                    : 'bg-white/5 text-text-primary'
                }`}
              >
                <p className="text-sm whitespace-pre-line">{message.content}</p>
                <p
                  className={`text-xs mt-2 ${
                    message.role === 'user' ? 'text-white/70' : 'text-text-muted'
                  }`}
                >
                  {new Date(message.timestamp).toLocaleTimeString()}
                </p>
              </div>
            </div>
          </div>
        ))}
        {loading && (
          <div className="flex justify-start">
            <div className="flex gap-3 max-w-[85%]">
              <div className="flex-shrink-0 w-8 h-8 rounded-full bg-gradient-to-br from-accent-secondary to-accent-primary flex items-center justify-center">
                <Bot size={16} className="text-white" />
              </div>
              <div className="rounded-2xl px-4 py-3 bg-white/5">
                <div className="flex gap-2">
                  <div className="w-2 h-2 bg-text-muted rounded-full animate-bounce"></div>
                  <div className="w-2 h-2 bg-text-muted rounded-full animate-bounce" style={{ animationDelay: '0.2s' }}></div>
                  <div className="w-2 h-2 bg-text-muted rounded-full animate-bounce" style={{ animationDelay: '0.4s' }}></div>
                </div>
              </div>
            </div>
          </div>
        )}
        <div ref={messagesEndRef} />
      </div>

      <div className="border-t border-white/10 p-4">
        <div className="flex gap-2">
          <input
            type="text"
            value={input}
            onChange={(e) => setInput(e.target.value)}
            onKeyPress={(e) => e.key === 'Enter' && handleSend()}
            placeholder="Ask me anything about your restaurant data..."
            className="flex-1 px-4 py-3 border border-white/10 bg-white/5 text-text-primary rounded-lg focus:ring-2 focus:ring-accent-primary/60 focus:border-transparent"
            disabled={loading}
          />
          <button
            onClick={handleSend}
            disabled={loading || !input.trim()}
            className="px-6 py-3 bg-accent-primary text-white rounded-lg hover:bg-accent-primary/90 transition disabled:bg-white/10 disabled:cursor-not-allowed"
          >
            <Send size={20} />
          </button>
        </div>
        <p className="text-xs text-text-muted mt-2">
          Try asking: "What are my biggest expenses?" or "How can I reduce costs?"
        </p>
      </div>
    </div>
  )
}
