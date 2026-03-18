import React, { useState, useEffect } from 'react'
import { BarChart3, TrendingUp, Banknote, Landmark, Download, Plus, ArrowUpRight } from 'lucide-react'
import { BarChart, Bar, XAxis, YAxis, CartesianGrid, Tooltip, ResponsiveContainer, Cell } from 'recharts'
import axios from 'axios'

const API_URL = import.meta.env.VITE_API_URL || 'http://localhost:8001'

const Income = () => {
  const [incomes, setIncomes] = useState([])
  const [loading, setLoading] = useState(true)

  useEffect(() => {
    axios.get(`${API_URL}/api/income`)
      .then((res) => {
        setIncomes(res.data)
        setLoading(false)
      })
      .catch(() => setLoading(false))
  }, [])

  const totalIncome = incomes.reduce((acc, curr) => acc + (curr.amount || 0), 0)

  const sourceData = incomes.reduce((acc, curr) => {
    const source = curr.source || 'Other'
    const existing = acc.find((i) => i.name === source)
    if (existing) existing.value += curr.amount || 0
    else acc.push({ name: source, value: curr.amount || 0 })
    return acc
  }, [])

  const COLORS = ['#06b6d4', '#f59e0b', '#22c55e', '#ef4444', '#38bdf8']

  return (
    <div className="space-y-8 animate-in fade-in duration-700">
      <div className="flex flex-col md:flex-row justify-between items-start md:items-center gap-6">
        <div>
          <h2 className="text-3xl font-black text-text-primary tracking-tight flex items-center gap-3">
            <BarChart3 className="text-accent-secondary" size={32} />
            Revenue Stream
          </h2>
          <p className="text-text-muted text-xs mt-2 font-medium">Real-time tracking of inflow from all sales channels.</p>
        </div>

        <div className="flex gap-3">
          <button className="btn btn-secondary text-[10px] font-bold uppercase tracking-widest border-accent-secondary/20 hover:border-accent-secondary/40">
            <Download size={14} />
            Sales Report
          </button>
          <button className="btn bg-accent-secondary hover:bg-accent-secondary/90 text-white shadow-xl shadow-accent-secondary/20 text-[10px] font-bold uppercase tracking-widest px-5 py-2.5 rounded-xl flex items-center gap-2">
            <Plus size={14} />
            New Sale
          </button>
        </div>
      </div>

      <div className="grid grid-cols-1 md:grid-cols-4 gap-6">
        <div className="glass-card p-6 border-accent-secondary/20 bg-accent-secondary/5">
          <p className="text-[10px] font-black uppercase tracking-widest text-text-muted mb-2">Total Inflow</p>
          <div className="flex items-end gap-2">
            <h3 className="text-2xl font-black text-text-primary">₹{totalIncome.toLocaleString()}</h3>
            <span className="text-[10px] font-bold text-success mb-1 flex items-center bg-success/10 px-1 rounded">
              <ArrowUpRight size={10} className="mr-0.5" />
              14%
            </span>
          </div>
        </div>
        <div className="glass-card p-6">
          <p className="text-[10px] font-black uppercase tracking-widest text-text-muted mb-2">UPI Pulse</p>
          <div className="flex items-center gap-3">
            <Landmark className="text-accent-primary" size={20} />
            <h3 className="text-xl font-black text-text-primary">82%</h3>
          </div>
        </div>
        <div className="glass-card p-6">
          <p className="text-[10px] font-black uppercase tracking-widest text-text-muted mb-2">Aggregators</p>
          <div className="flex items-center gap-3">
            <TrendingUp className="text-accent-secondary" size={20} />
            <h3 className="text-xl font-black text-text-primary">18%</h3>
          </div>
        </div>
        <div className="glass-card p-6">
          <p className="text-[10px] font-black uppercase tracking-widest text-text-muted mb-2">Average Ticket</p>
          <h3 className="text-xl font-black text-text-primary">₹482</h3>
        </div>
      </div>

      <div className="grid grid-cols-1 lg:grid-cols-12 gap-8">
        <div className="lg:col-span-12 glass-card p-8 bg-gradient-to-br from-white/[0.01] to-accent-secondary/[0.05]">
          <h4 className="text-sm font-black uppercase tracking-widest text-text-primary mb-8 flex items-center gap-2">
            <div className="w-1.5 h-4 bg-accent-secondary rounded-full"></div>
            Source Distribution
          </h4>
          <div className="h-[300px] w-full">
            <ResponsiveContainer width="100%" height="100%">
              <BarChart data={sourceData}>
                <CartesianGrid strokeDasharray="3 3" stroke="#ffffff03" vertical={false} />
                <XAxis
                  dataKey="name"
                  axisLine={false}
                  tickLine={false}
                  tick={{ fill: '#94a3b8', fontSize: 10, fontWeight: 800 }}
                  dy={10}
                />
                <YAxis
                  axisLine={false}
                  tickLine={false}
                  tick={{ fill: '#94a3b8', fontSize: 10, fontWeight: 800 }}
                />
                <Tooltip
                  cursor={{ fill: '#ffffff05' }}
                  contentStyle={{ backgroundColor: '#0b0f14', border: '1px solid #ffffff10', borderRadius: '16px', boxShadow: '0 20px 25px -5px rgba(0,0,0,0.3)' }}
                />
                <Bar dataKey="value" radius={[8, 8, 0, 0]} barSize={60}>
                  {sourceData.map((entry, index) => (
                    <Cell key={`cell-${index}`} fill={COLORS[index % COLORS.length]} fillOpacity={0.8} />
                  ))}
                </Bar>
              </BarChart>
            </ResponsiveContainer>
          </div>
        </div>
      </div>

      <div className="glass-card !p-0 overflow-hidden border-accent-secondary/10">
        <div className="overflow-x-auto">
          <table className="w-full text-left font-sans">
            <thead className="bg-accent-secondary/5">
              <tr>
                <th className="px-6 py-4 text-[10px] font-black uppercase tracking-widest text-accent-secondary">Timestamp</th>
                <th className="px-6 py-4 text-[10px] font-black uppercase tracking-widest text-accent-secondary">Channel</th>
                <th className="px-6 py-4 text-[10px] font-black uppercase tracking-widest text-accent-secondary">Mode</th>
                <th className="px-6 py-4 text-[10px] font-black uppercase tracking-widest text-accent-secondary">Settlement</th>
                <th className="px-6 py-4 text-[10px] font-black uppercase tracking-widest text-accent-secondary text-right">Credit</th>
              </tr>
            </thead>
            <tbody className="divide-y divide-white/5">
              {loading ? (
                <tr><td colSpan="5" className="px-6 py-12 text-center text-[10px] font-bold uppercase tracking-widest text-text-muted">Analyzing sales data...</td></tr>
              ) : incomes.length === 0 ? (
                <tr><td colSpan="5" className="px-6 py-12 text-center text-[10px] font-bold uppercase tracking-widest text-text-muted italic">Void. No revenue detected.</td></tr>
              ) : incomes.map((income, idx) => (
                <tr key={income.id} className="hover:bg-accent-secondary/[0.02] transition-colors group">
                  <td className="px-6 py-5 text-[10px] font-bold text-text-muted uppercase">{income.date}</td>
                  <td className="px-6 py-5">
                    <span className="text-[10px] font-black uppercase tracking-widest px-2.5 py-1 rounded-lg bg-accent-primary/10 text-accent-primary border border-accent-primary/20">
                      {income.source || 'Other'}
                    </span>
                  </td>
                  <td className="px-6 py-5">
                    <div className="flex items-center gap-2">
                      {income.payment_mode === 'UPI' ? <Landmark size={14} className="text-success" /> : <Banknote size={14} className="text-warning" />}
                      <span className="text-[11px] font-bold text-text-primary uppercase">{income.payment_mode || 'Cash'}</span>
                    </div>
                  </td>
                  <td className="px-6 py-5 text-[10px] font-bold text-success uppercase tracking-widest">Instant</td>
                  <td className="px-6 py-5 text-right font-black text-text-primary text-sm font-mono">+₹{income.amount.toLocaleString()}</td>
                </tr>
              ))}
            </tbody>
          </table>
        </div>
      </div>
    </div>
  )
}

export default Income
