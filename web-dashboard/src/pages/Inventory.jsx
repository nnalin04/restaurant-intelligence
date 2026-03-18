import React, { useState, useEffect } from 'react'
import { motion } from 'framer-motion'
import { Package, Search, Plus, RefreshCw, AlertTriangle, ChevronUp, ChevronDown, TrendingUp, Zap } from 'lucide-react'
import axios from 'axios'

const API_URL = import.meta.env.VITE_API_URL || 'http://localhost:8001'

const Inventory = () => {
  const [items, setItems] = useState([])
  const [loading, setLoading] = useState(true)
  const [filter, setFilter] = useState('')

  useEffect(() => {
    axios.get(`${API_URL}/api/inventory`)
      .then((res) => {
        setItems(res.data)
        setLoading(false)
      })
      .catch(() => setLoading(false))
  }, [])

  const handleUpdate = async (item, delta) => {
    try {
      const response = await axios.put(`${API_URL}/api/inventory/${item.id}`, {
        quantity: Math.max(0, item.quantity + delta),
      })
      setItems(items.map((i) => (i.id === response.data.id ? response.data : i)))
    } catch (err) {
      console.error('Failed to update inventory', err)
    }
  }

  const filteredItems = items.filter((i) => i.item_name.toLowerCase().includes(filter.toLowerCase()))

  return (
    <div className="space-y-8 animate-in fade-in duration-700">
      <div className="flex flex-col md:flex-row justify-between items-start md:items-center gap-6">
        <div>
          <h2 className="text-3xl font-black text-text-primary tracking-tight flex items-center gap-3">
            <Package className="text-accent-primary" size={32} />
            Supply Vault
          </h2>
          <p className="text-text-muted text-xs mt-2 font-medium">Monitor stock levels and predict depletion cycles.</p>
        </div>

        <div className="flex gap-3">
          <button className="btn btn-secondary text-[10px] font-bold uppercase tracking-widest" onClick={() => window.location.reload()}>
            <RefreshCw size={14} className="mr-1" />
            Sync Inventory
          </button>
          <button className="btn btn-primary text-[10px] font-bold uppercase tracking-widest px-6 shadow-2xl shadow-accent-primary/30">
            <Plus size={14} className="mr-1" />
            Add SKU
          </button>
        </div>
      </div>

      <div className="grid grid-cols-1 md:grid-cols-3 gap-6">
        <div className="glass-card group hover:border-accent-primary/40 transition-all">
          <div className="flex justify-between items-start">
            <div>
              <p className="text-[10px] font-black uppercase tracking-widest text-text-muted mb-2">Health Index</p>
              <h3 className="text-4xl font-black text-text-primary">94<span className="text-lg text-accent-primary">%</span></h3>
            </div>
            <div className="w-12 h-12 rounded-2xl bg-success/10 flex items-center justify-center text-success group-hover:scale-110 transition-transform">
              <Zap size={24} />
            </div>
          </div>
          <div className="mt-4 h-1.5 w-full bg-white/5 rounded-full overflow-hidden">
            <div className="h-full bg-success w-[94%]" />
          </div>
        </div>
        <div className="glass-card group">
          <div className="flex justify-between items-start">
            <div>
              <p className="text-[10px] font-black uppercase tracking-widest text-text-muted mb-2">Critical Alerts</p>
              <h3 className="text-4xl font-black text-error">02</h3>
            </div>
            <div className="w-12 h-12 rounded-2xl bg-error/10 flex items-center justify-center text-error group-hover:animate-bounce">
              <AlertTriangle size={24} />
            </div>
          </div>
          <p className="text-[10px] font-bold text-error mt-4 uppercase tracking-widest">Action Required Immediately</p>
        </div>
        <div className="glass-card">
          <p className="text-[10px] font-black uppercase tracking-widest text-text-muted mb-2">Usage Trend</p>
          <div className="flex items-center gap-3">
            <TrendingUp className="text-accent-secondary" size={24} />
            <h3 className="text-2xl font-black text-text-primary uppercase tracking-tighter">Accelerating</h3>
          </div>
          <p className="text-[10px] font-bold text-text-muted mt-2 uppercase tracking-widest">+12% VS HISTORIC AVG</p>
        </div>
      </div>

      <div className="glass-card !p-0 border-white/5 overflow-hidden">
        <div className="p-6 border-b border-white/5 flex flex-col md:flex-row justify-between items-center gap-4">
          <div className="relative w-full md:w-96">
            <Search className="absolute left-4 top-1/2 -translate-y-1/2 text-text-muted" size={16} />
            <input
              type="text"
              placeholder="FILTER SKU..."
              value={filter}
              onChange={(e) => setFilter(e.target.value)}
              className="input-field !pl-12 !py-3 !text-[10px] font-black uppercase tracking-widest"
            />
          </div>
          <div className="flex gap-4 items-center">
            <span className="text-[10px] font-black uppercase tracking-[0.2em] text-text-muted">Status Sort:</span>
            <div className="flex p-0.5 bg-white/5 rounded-lg">
              <button className="px-3 py-1.5 text-[9px] font-black uppercase tracking-widest bg-accent-primary text-white rounded-md shadow-lg">All</button>
              <button className="px-3 py-1.5 text-[9px] font-black uppercase tracking-widest text-text-muted hover:text-text-primary">Low</button>
            </div>
          </div>
        </div>

        <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-0 divide-x divide-y divide-white/5">
          {loading ? (
            <div className="col-span-3 py-24 text-center text-[10px] font-bold uppercase tracking-widest text-text-muted animate-pulse">
              Initializing vault protocols...
            </div>
          ) : filteredItems.length === 0 ? (
            <div className="col-span-3 py-24 text-center text-[10px] font-bold uppercase tracking-widest text-text-muted">
              No SKUs identified in current sector.
            </div>
          ) : (
            filteredItems.map((item, idx) => (
              <motion.div
                key={item.id}
                initial={{ opacity: 0 }}
                animate={{ opacity: 1 }}
                transition={{ delay: idx * 0.05 }}
                className="p-8 group hover:bg-white/[0.01] transition-all relative overflow-hidden"
              >
                {item.quantity <= item.min_threshold && (
                  <div className="absolute top-0 right-0 w-24 h-24 bg-error/5 rotate-45 translate-x-12 -translate-y-12 pointer-events-none border-b border-error/10"></div>
                )}

                <div className="flex justify-between items-start mb-6">
                  <div className="w-12 h-12 rounded-2xl bg-white/5 flex items-center justify-center text-text-muted group-hover:text-accent-primary transition-colors border border-white/5">
                    <Package size={20} />
                  </div>
                  {item.quantity <= item.min_threshold && (
                    <span className="text-[9px] font-black bg-error text-white px-2 py-0.5 rounded uppercase tracking-widest animate-pulse">Critical</span>
                  )}
                </div>

                <h4 className="text-sm font-black text-text-primary uppercase tracking-tight mb-1">{item.item_name}</h4>
                <p className="text-[10px] font-bold text-text-muted uppercase tracking-widest mb-6">Master Stock ID: {item.id.toString().slice(0, 8)}</p>

                <div className="flex items-end justify-between">
                  <div>
                    <p className="text-[10px] font-black uppercase tracking-widest text-text-muted mb-1">In Stock</p>
                    <h5 className={`text-2xl font-black ${item.quantity <= item.min_threshold ? 'text-error' : 'text-success'}`}>
                      {item.quantity} <span className="text-xs">{item.unit}</span>
                    </h5>
                  </div>
                  <div className="flex flex-col gap-1">
                    <button
                      onClick={() => handleUpdate(item, 1)}
                      className="w-8 h-8 rounded-lg bg-white/5 hover:bg-success hover:text-white flex items-center justify-center transition-all border border-white/5"
                    >
                      <ChevronUp size={16} />
                    </button>
                    <button
                      onClick={() => handleUpdate(item, -1)}
                      className="w-8 h-8 rounded-lg bg-white/5 hover:bg-error hover:text-white flex items-center justify-center transition-all border border-white/5"
                    >
                      <ChevronDown size={16} />
                    </button>
                  </div>
                </div>

                <div className="mt-6 space-y-2">
                  <div className="flex justify-between items-center text-[10px] font-bold uppercase tracking-widest">
                    <span className="text-text-muted opacity-60">Safety Margin</span>
                    <span className="text-text-primary">{item.min_threshold} {item.unit}</span>
                  </div>
                  <div className="h-1.5 w-full bg-white/5 rounded-full overflow-hidden border border-white/5 p-[1px]">
                    <motion.div
                      initial={{ width: 0 }}
                      animate={{ width: `${Math.min((item.quantity / (item.min_threshold * 2)) * 100, 100)}%` }}
                      className={`h-full rounded-full ${item.quantity <= item.min_threshold ? 'bg-error shadow-[0_0_8px_rgba(239,68,68,0.4)]' : 'bg-accent-primary'}`}
                    />
                  </div>
                </div>
              </motion.div>
            ))
          )}
        </div>
      </div>
    </div>
  )
}

export default Inventory
