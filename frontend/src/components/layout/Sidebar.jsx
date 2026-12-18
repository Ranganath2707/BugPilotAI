
import { NavLink } from 'react-router-dom'
import {
  Bug,
  ChevronLeft,
  ChevronRight,
  X,
} from 'lucide-react'

import { navigation } from '../../constants/navigation'

function Sidebar({
  collapsed,
  onToggle,
  mobileOpen,
  onClose,
}) {
  return (
    <>
      {mobileOpen && (
        <button
          aria-label="Close navigation"
          onClick={onClose}
          className="fixed inset-0 z-40 bg-black/60 lg:hidden"
        />
      )}

      <aside
        className={`
          fixed inset-y-0 left-0 z-50
          flex flex-col
          border-r border-border
          bg-sidebar
          transition-all duration-300
          ${collapsed ? 'lg:w-20' : 'lg:w-64'}
          w-64
          ${mobileOpen
            ? 'translate-x-0'
            : '-translate-x-full lg:translate-x-0'}
        `}
      >
        {/* Brand */}

        <div className="flex h-20 items-center gap-3 border-b border-border px-5">

          <div className="flex h-10 w-10 shrink-0 items-center justify-center rounded-xl bg-brand shadow-lg shadow-brand/20">
            <Bug size={24} />
          </div>

          <div className={collapsed ? 'lg:hidden' : ''}>
            <h1 className="whitespace-nowrap text-xl font-bold">
              BugPilot
              <span className="text-brand-light"> AI</span>
            </h1>

            <p className="text-xs text-text-secondary">
              Intelligent QA Platform
            </p>
          </div>

          <button
            onClick={onClose}
            aria-label="Close sidebar"
            className="ml-auto lg:hidden"
          >
            <X size={20} />
          </button>

        </div>

        {/* Navigation */}

        <nav className="flex-1 overflow-y-auto px-3 py-5">

          <p
            className={`mb-3 px-3 text-[10px] font-semibold tracking-widest text-text-secondary ${
              collapsed ? 'lg:hidden' : ''
            }`}
          >
            WORKSPACE
          </p>

          <div className="space-y-1">

            {navigation.map((item) => {
              const Icon = item.icon

              return (
                <NavLink
                  key={item.path}
                  to={item.path}
                  end={item.path === '/'}
                  title={item.name}
                  aria-label={item.name}
                  onClick={onClose}
                  className={({ isActive }) => `
                    flex items-center gap-3
                    rounded-xl px-3 py-3
                    text-sm font-medium
                    transition-colors
                    ${collapsed ? 'lg:justify-center' : ''}
                    ${isActive
                      ? 'bg-brand/15 text-brand-light'
                      : 'text-text-secondary hover:bg-panel hover:text-white'}
                  `}
                >
                  <Icon
                    size={20}
                    className="shrink-0"
                  />

                  <span
                    className={`whitespace-nowrap ${
                      collapsed ? 'lg:hidden' : ''
                    }`}
                  >
                    {item.name}
                  </span>

                </NavLink>
              )
            })}

          </div>

        </nav>

        {/* Footer */}

        <div className="border-t border-border p-3">

          <div
            className={`mb-3 rounded-xl border border-border bg-panel p-3 ${
              collapsed ? 'lg:hidden' : ''
            }`}
          >
            <p className="text-xs font-medium text-brand-light">
              BugPilot AI
            </p>

            <p className="mt-1 text-xs text-text-secondary">
              Version 1.0.0
            </p>
          </div>

          <button
            onClick={onToggle}
            aria-label={
              collapsed
                ? 'Expand sidebar'
                : 'Collapse sidebar'
            }
            className="hidden w-full items-center justify-center gap-2 rounded-lg py-2 text-text-secondary hover:bg-panel hover:text-white lg:flex"
          >
            {collapsed
              ? <ChevronRight size={20} />
              : <ChevronLeft size={20} />}

            {!collapsed && (
              <span className="text-sm">
                Collapse Sidebar
              </span>
            )}

          </button>

        </div>

      </aside>
    </>
  )
}

export default Sidebar
