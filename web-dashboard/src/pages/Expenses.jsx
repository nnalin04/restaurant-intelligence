import React, { useState, useEffect } from 'react'
import { motion } from 'framer-motion'
import { Receipt, Search, Filter, Plus, Download, ChevronRight, TrendingUp } from 'lucide-react'
import axios from 'axios'

const API_URL = import.meta.env.VITE_API_URL || 'http://localhost:8001'

const Expenses = () => {
  const [expenses, setExpenses] = useState([])
  const [loading, setLoading] = useState(true)
  const [filter, setFilter] = useState('')

  useEffect(() => {
    axios.get(`${API_URL}/api/expenses`)
      .then((res) => {
        setExpenses(res.data)
        setLoading(false)
      })
      .catch(() => setLoading(false))
  }, [])

  const filteredExpenses = expenses.filter((expense) =>
    (expense.vendor || '').toLowerCase().includes(filter.toLowerCase()) ||
    (expense.category || '').toLowerCase().includes(filter.toLowerCase())
  )

  const totalExpense = expenses.reduce((acc, curr) => acc + (curr.amount || 0), 0)

  return (
    <div className="space-y-8 animate-in fade-in duration-700">
      <div className="flex flex-col md:flex-row justify-between items-start md:items-center gap-6">
        <div>
          <h2 className="text-3xl font-black text-text-primary tracking-tight flex items-center gap-3">
            <Receipt className="text-accent-primary" size={32} />
            Expense Ledger
          </h2>
          <p className="text-text-muted text-xs mt-2 font-medium">
            Verify and manage every penny spent on operations.
          </p>
        </div>

        <div className="flex gap-3">
          <button className="btn btn-secondary text-[10px] font-bold uppercase tracking-widest">
            <Download size={14} />
            CSV Export
          </button>
          <button className="btn btn-primary text-[10px] font-bold uppercase tracking-widest">
            <Plus size={14} />
            Log Custom
          </button>
        </div>
      </div>

      <div className="grid grid-cols-1 md:grid-cols-3 gap-6">
        <div className="glass-card p-6">
          <p className="text-[10px] font-black uppercase tracking-widest text-text-muted mb-2">Total Outflow</p>
          <div className="flex items-end gap-2">
            <h3 className="text-3xl font-black text-text-primary">₹{totalExpense.toLocaleString()}</h3>
            <span className="text-xs font-bold text-success mb-1 flex items-center">
              <TrendingUp size={12} className="mr-0.5" />
              -2.1%
            </span>
          </div>
        </div>
        <div className="glass-card p-6">
          <p className="text-[10px] font-black uppercase tracking-widest text-text-muted mb-2">Highest Category</p>
          <h3 className="text-xl font-bold text-text-primary uppercase tracking-tight">
            {expenses[0]?.category || 'Raw Materials'}
          </h3>
          <p className="text-[10px] font-bold text-text-muted mt-1">42% OF TOTAL SPEND</p>
        </div>
        <div className="glass-card p-6">
          <p className="text-[10px] font-black uppercase tracking-widest text-text-muted mb-2">Active Vendors</p>
          <h3 className="text-xl font-bold text-text-primary uppercase tracking-tight">
            {new Set(expenses.map((e) => e.vendor).filter(Boolean)).size || 0} Partners
          </h3>
          <p className="text-[10px] font-bold text-text-muted mt-1">TOP: LOCAL MANDI</p>
        </div>
      </div>

      <div className="glass-card !p-0 overflow-hidden">
        <div className="p-6 border-b border-white/10 flex flex-col md:flex-row justify-between items-center gap-4">
          <div className="relative w-full md:w-96">
            <div className="absolute left-4 top-1/2 -translate-y-1/2 text-text-muted">
              <Search size={16} />
            </div>
            <input
              type="text"
              placeholder="SEARCH VENDOR OR CATEGORY..."
              value={filter}
              onChange={(e) => setFilter(e.target.value)}
              className="input-field !pl-12 !py-3 !text-[10px] font-bold uppercase tracking-widest"
            />
          </div>
          <div className="flex gap-2">
            <button className="btn btn-secondary !py-2.5 !px-4 text-[10px] font-bold uppercase tracking-widest">
              <Filter size={14} />
              Filter
            </button>
          </div>
        </div>

        <div className="overflow-x-auto">
          <table className="w-full text-left">
            <thead className="bg-white/[0.02]">
              <tr>
                <th className="px-6 py-4 text-[10px] font-black uppercase tracking-[0.2em] text-text-muted">Details</th>
                <th className="px-6 py-4 text-[10px] font-black uppercase tracking-[0.2em] text-text-muted">Category</th>
                <th className="px-6 py-4 text-[10px] font-black uppercase tracking-[0.2em] text-text-muted">Value</th>
                <th className="px-6 py-4 text-[10px] font-black uppercase tracking-[0.2em] text-text-muted">Audit</th>
                <th className="px-6 py-4 w-10"></th>
              </tr>
            </thead>
            <tbody className="divide-y divide-white/5">
              {loading ? (
                <tr>
                  <td colSpan="5" className="px-6 py-12 text-center text-text-muted text-xs uppercase tracking-widest font-bold">
                    Synchronizing ledger...
                  </td>
                </tr>
              ) : filteredExpenses.length === 0 ? (
                <tr>
                  <td colSpan="5" className="px-6 py-12 text-center text-text-muted text-xs uppercase tracking-widest font-bold italic">
                    No records found matching criteria.
                  </td>
                </tr>
              ) : (
                filteredExpenses.map((expense, idx) => {
                  const confidenceScore = typeof expense.ai_confidence === 'number' ? expense.ai_confidence : 0
                  return (
                    <motion.tr
                      key={expense.id}
                      initial={{ opacity: 0, y: 10 }}
                      animate={{ opacity: 1, y: 0 }}
                      transition={{ delay: idx * 0.05 }}
                      className="hover:bg-white/[0.02] transition-colors group cursor-pointer"
                    >
                      <td className="px-6 py-5">
                        <p className="text-xs font-black text-text-primary uppercase tracking-tight group-hover:text-accent-primary transition-colors">
                          {expense.vendor || 'Unknown Vendor'}
                        </p>
                        <p className="text-[10px] font-bold text-text-muted mt-1">{expense.date}</p>
                      </td>
                      <td className="px-6 py-5">
                        <span className="text-[10px] font-black uppercase tracking-widest px-2.5 py-1 rounded-lg bg-white/5 border border-white/10 text-text-muted">
                          {expense.category}
                        </span>
                      </td>
                      <td className="px-6 py-5 font-black text-text-primary text-sm tracking-tight text-white">
                        ₹{expense.amount.toLocaleString()}
                      </td>
                      <td className="px-6 py-5">
                        <div className="flex items-center gap-2">
                          <span className={`w-1.5 h-1.5 rounded-full ${confidenceScore > 0.9 ? 'bg-success shadow-[0_0_8px_rgba(34,197,94,0.4)]' : 'bg-warning'}`}></span>
                          <span className="text-[10px] font-black uppercase tracking-widest text-text-muted">
                            {confidenceScore > 0.9 ? 'Verified' : 'Review Req.'}
                          </span>
                        </div>
                      </td>
                      <td className="px-6 py-5">
                        <ChevronRight size={16} className="text-text-muted group-hover:text-accent-primary transform group-hover:translate-x-1 transition-all" />
                      </td>
                    </motion.tr>
                  )
                })
              )}
            </tbody>
          </table>
        </div>
      </div>
    </div>
  )
}

export default Expenses
