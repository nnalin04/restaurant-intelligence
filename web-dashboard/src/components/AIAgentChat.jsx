import React, { useState, useEffect, useRef } from 'react'
import axios from 'axios'
import { Send, Bot, User, Sparkles, TrendingUp, AlertTriangle, CheckCircle } from 'lucide-react'

const API_URL = import.meta.env.VITE_API_URL || 'http://localhost:8001'

export default function AIAgentChat({ dashboardData, expenses }) {
  const [messages, setMessages] = useState([])
  const [input, setInput] = useState('')
  const [loading, setLoading] = useState(false)
  const messagesEndRef = useRef(null)

  useEffect(() => {
    // Auto-generate initial insights when component mounts
    generateInitialInsights()
  }, [dashboardData, expenses])

  useEffect(() => {
    scrollToBottom()
  }, [messages])

  const scrollToBottom = () => {
    messagesEndRef.current?.scrollIntoView({ behavior: 'smooth' })
  }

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
    const approvedExpenses = expenseList.filter((e) => e.status === 'approved')
    const totalExpenses = data.total_expenses
    const categoryBreakdown = data.categories_breakdown || []

    let insights = ''

    // Monthly spending analysis
    const avgMonthlyExpense = totalExpenses
    insights += `📊 **Financial Overview:**\n`
    insights += `- Total Approved Expenses: ₹${totalExpenses.toFixed(2)}\n`
    insights += `- Number of Transactions: ${data.expense_count}\n`
    insights += `- Pending Approvals: ${data.pending_count}\n\n`

    // Category analysis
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

    // What's working well
    insights += `✅ **What You're Doing Well:**\n`
    if (data.pending_count <= 3) {
      insights += `- Excellent expense approval workflow - only ${data.pending_count} pending items\n`
    }
    if (categoryBreakdown.find(c => c.name === 'Staff')) {
      insights += `- Good investment in staff - essential for quality service\n`
    }
    insights += `- Systematic expense tracking with ${data.expense_count} recorded transactions\n\n`

    // Areas for improvement
    insights += `⚠️ **Areas for Improvement:**\n`
    if (data.pending_count > 5) {
      insights += `- ${data.pending_count} expenses pending approval - review backlog\n`
    }
    
    const foodCategory = categoryBreakdown.find(c => c.name === 'Food')
    if (foodCategory && (foodCategory.value / totalExpenses) > 0.5) {
      insights += `- Food costs are ${((foodCategory.value / totalExpenses) * 100).toFixed(1)}% of total - consider negotiating with suppliers\n`
    }

    const utilityCategory = categoryBreakdown.find(c => c.name === 'Utilities')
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
      // Create context for AI
      const context = {
        total_expenses: dashboardData?.total_expenses || 0,
        expense_count: dashboardData?.expense_count || 0,
        pending_count: dashboardData?.pending_count || 0,
        categories: dashboardData?.categories_breakdown || [],
        recent_expenses: expenses.slice(0, 5),
      }

      // Call backend AI endpoint
      const response = await axios.post(`${API_URL}/api/ai/chat`, {
        message: input,
        context: context,
      })

      const aiMessage = {
        role: 'assistant',
        content: response.data.response || 'I analyzed your request. How else can I help?',
        timestamp: new Date(),
      }

      setMessages((prev) => [...prev, aiMessage])
    } catch (error) {
      // Fallback to local analysis if API fails
      const fallbackResponse = generateSmartResponse(input, dashboardData, expenses)
      
      const aiMessage = {
        role: 'assistant',
        content: fallbackResponse,
        timestamp: new Date(),
      }

      setMessages((prev) => [...prev, aiMessage])
    } finally {
      setLoading(false)
    }
  }

  const generateSmartResponse = (question, data, expenseList) => {
    const lowerQ = question.toLowerCase()

    if (lowerQ.includes('expense') || lowerQ.includes('spending') || lowerQ.includes('cost')) {
      return `Based on your data:\n\n- Total expenses: ₹${data.total_expenses.toFixed(2)}\n- Approved transactions: ${data.expense_count}\n- Pending review: ${data.pending_count}\n\nYour main expense categories are: ${data.categories_breakdown.map(c => c.name).join(', ')}. Would you like detailed analysis of any specific category?`
    }

    if (lowerQ.includes('improve') || lowerQ.includes('better') || lowerQ.includes('reduce')) {
      return `Here are my recommendations to improve your operations:\n\n1. **Reduce Food Waste**: Implement portion control and inventory tracking\n2. **Negotiate Better Rates**: Bulk purchasing with reliable suppliers\n3. **Energy Efficiency**: LED lighting and energy-efficient appliances\n4. **Staff Training**: Reduce errors and improve service quality\n5. **Monitor Daily**: Track expenses daily to catch issues early`
    }

    if (lowerQ.includes('category') || lowerQ.includes('breakdown')) {
      let response = 'Here\'s your expense breakdown:\n\n'
      data.categories_breakdown.forEach((cat) => {
        const percent = ((cat.value / data.total_expenses) * 100).toFixed(1)
        response += `- ${cat.name}: ₹${cat.value.toFixed(2)} (${percent}%)\n`
      })
      return response
    }

    if (lowerQ.includes('monthly') || lowerQ.includes('trend')) {
      return `To see monthly trends, I need more historical data. Currently, I can see ${data.expense_count} approved expenses totaling ₹${data.total_expenses.toFixed(2)}. Keep logging expenses daily to build trend analysis.`
    }

    if (lowerQ.includes('revenue') || lowerQ.includes('income') || lowerQ.includes('profit')) {
      return `Currently, I'm tracking expenses only. To calculate profit, we need:\n\n1. Revenue data (daily sales)\n2. Cost of goods sold\n3. Operating expenses (already tracking)\n\nWould you like me to help you set up revenue tracking?`
    }

    return `I can help you with:\n\n📊 Expense analysis and trends\n💰 Budget recommendations\n📈 Cost optimization strategies\n⚠️ Identify spending anomalies\n✅ Best practices for restaurant operations\n\nWhat specific aspect would you like to explore?`
  }

  return (
    <div className=\"bg-white rounded-xl shadow-sm border border-gray-200 flex flex-col h-[600px]\">\n      {/* Header */}\n      <div className=\"bg-gradient-to-r from-blue-600 to-indigo-600 p-4 rounded-t-xl\">\n        <div className=\"flex items-center gap-3\">\n          <div className=\"bg-white/20 p-2 rounded-lg\">\n            <Sparkles className=\"text-white\" size={24} />\n          </div>\n          <div>\n            <h3 className=\"text-white font-bold text-lg\">AI Restaurant Advisor</h3>\n            <p className=\"text-blue-100 text-sm\">Smart insights & recommendations</p>\n          </div>\n        </div>\n      </div>\n\n      {/* Messages */}\n      <div className=\"flex-1 overflow-y-auto p-4 space-y-4\">\n        {messages.map((message, index) => (\n          <div\n            key={index}\n            className={`flex ${message.role === 'user' ? 'justify-end' : 'justify-start'}`}\n          >\n            <div\n              className={`flex gap-3 max-w-[85%] ${\n                message.role === 'user' ? 'flex-row-reverse' : 'flex-row'\n              }`}\n            >\n              <div\n                className={`flex-shrink-0 w-8 h-8 rounded-full flex items-center justify-center ${\n                  message.role === 'user'\n                    ? 'bg-blue-600'\n                    : 'bg-gradient-to-br from-purple-500 to-pink-500'\n                }`}\n              >\n                {message.role === 'user' ? (\n                  <User size={16} className=\"text-white\" />\n                ) : (\n                  <Bot size={16} className=\"text-white\" />\n                )}\n              </div>\n              <div\n                className={`rounded-2xl px-4 py-3 ${\n                  message.role === 'user'\n                    ? 'bg-blue-600 text-white'\n                    : 'bg-gray-100 text-gray-900'\n                }`}\n              >\n                <p className=\"text-sm whitespace-pre-line\">{message.content}</p>\n                <p\n                  className={`text-xs mt-2 ${\n                    message.role === 'user' ? 'text-blue-100' : 'text-gray-500'\n                  }`}\n                >\n                  {new Date(message.timestamp).toLocaleTimeString()}\n                </p>\n              </div>\n            </div>\n          </div>\n        ))}\n        {loading && (\n          <div className=\"flex justify-start\">\n            <div className=\"flex gap-3 max-w-[85%]\">\n              <div className=\"flex-shrink-0 w-8 h-8 rounded-full bg-gradient-to-br from-purple-500 to-pink-500 flex items-center justify-center\">\n                <Bot size={16} className=\"text-white\" />\n              </div>\n              <div className=\"rounded-2xl px-4 py-3 bg-gray-100\">\n                <div className=\"flex gap-2\">\n                  <div className=\"w-2 h-2 bg-gray-400 rounded-full animate-bounce\"></div>\n                  <div className=\"w-2 h-2 bg-gray-400 rounded-full animate-bounce\" style={{ animationDelay: '0.2s' }}></div>\n                  <div className=\"w-2 h-2 bg-gray-400 rounded-full animate-bounce\" style={{ animationDelay: '0.4s' }}></div>\n                </div>\n              </div>\n            </div>\n          </div>\n        )}\n        <div ref={messagesEndRef} />\n      </div>\n\n      {/* Input */}\n      <div className=\"border-t border-gray-200 p-4\">\n        <div className=\"flex gap-2\">\n          <input\n            type=\"text\"\n            value={input}\n            onChange={(e) => setInput(e.target.value)}\n            onKeyPress={(e) => e.key === 'Enter' && handleSend()}\n            placeholder=\"Ask me anything about your restaurant data...\"\n            className=\"flex-1 px-4 py-3 border border-gray-300 rounded-lg focus:ring-2 focus:ring-blue-500 focus:border-transparent\"\n            disabled={loading}\n          />\n          <button\n            onClick={handleSend}\n            disabled={loading || !input.trim()}\n            className=\"px-6 py-3 bg-blue-600 text-white rounded-lg hover:bg-blue-700 transition disabled:bg-gray-300 disabled:cursor-not-allowed\"\n          >\n            <Send size={20} />\n          </button>\n        </div>\n        <p className=\"text-xs text-gray-500 mt-2\">\n          💡 Try asking: \"What are my biggest expenses?\" or \"How can I reduce costs?\"\n        </p>\n      </div>\n    </div>\n  )
}
