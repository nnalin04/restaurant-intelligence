import React from 'react'
import { NavLink } from 'react-router-dom'
import { LayoutDashboard, Receipt, IndianRupee, Package, LogOut } from 'lucide-react'
import { useAuth } from '../context/AuthContext'

export default function Sidebar() {
  const { logout, user } = useAuth()

  const navItems = [
    { name: 'Dashboard', path: '/dashboard', icon: LayoutDashboard },
    { name: 'Expenses', path: '/expenses', icon: Receipt },
    { name: 'Income', path: '/income', icon: IndianRupee },
    { name: 'Inventory', path: '/inventory', icon: Package },
  ]

  const businessLabel = user?.business_name
    ? user.business_name
    : user?.business_id
      ? `Business ${user.business_id.slice(0, 8)}`
      : 'My Restaurant'

  return (
    <div className="w-64 min-h-screen bg-bg-secondary border-r border-white/10 shadow-xl flex flex-col">
      <div className="p-6">
        <h1 className="text-xl font-black tracking-tight text-text-primary">RestoIntel</h1>
        <p className="text-xs text-text-muted mt-1">Restaurant Intelligence Suite</p>
      </div>

      <nav className="flex-1 px-4 space-y-2">
        {navItems.map((item) => (
          <NavLink
            key={item.name}
            to={item.path}
            className={({ isActive }) =>
              `flex items-center gap-3 px-4 py-2 rounded-xl transition-all ${
                isActive
                  ? 'bg-accent-primary/20 text-accent-primary'
                  : 'text-text-secondary hover:bg-white/5'
              }`
            }
          >
            <item.icon size={20} />
            <span className="font-semibold">{item.name}</span>
          </NavLink>
        ))}
      </nav>

      <div className="p-4 border-t border-white/10">
        <div className="mb-4 px-4">
          <p className="text-xs font-semibold text-text-muted uppercase tracking-wider">Business</p>
          <p className="text-sm font-medium text-text-primary truncate">{businessLabel}</p>
        </div>
        <button
          onClick={logout}
          className="w-full flex items-center gap-3 px-4 py-2 text-error hover:bg-error/10 rounded-xl transition-all"
        >
          <LogOut size={20} />
          <span className="font-semibold">Logout</span>
        </button>
      </div>
    </div>
  )
}
