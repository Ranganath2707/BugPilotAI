
import { useState } from 'react'
import { Outlet } from 'react-router-dom'

import Sidebar from './Sidebar'
import Header from './Header'

function MainLayout() {
  const [collapsed, setCollapsed] = useState(false)
  const [mobileOpen, setMobileOpen] = useState(false)

  const handleMenuClick = () => {
    if (window.matchMedia('(min-width: 1024px)').matches) {
      setCollapsed((previous) => !previous)
    } else {
      setMobileOpen((previous) => !previous)
    }
  }

  return (
    <div className="min-h-screen bg-app-bg">

      <Sidebar
        collapsed={collapsed}
        mobileOpen={mobileOpen}
        onToggle={() =>
          setCollapsed((previous) => !previous)
        }
        onClose={() => setMobileOpen(false)}
      />

      <div
        className={`
          min-w-0 transition-all duration-300
          ${collapsed ? 'lg:ml-20' : 'lg:ml-64'}
        `}
      >
        <Header onMenuClick={handleMenuClick} />

        <main className="p-4 sm:p-6 lg:p-8">
          <Outlet />
        </main>

      </div>

    </div>
  )
}

export default MainLayout
