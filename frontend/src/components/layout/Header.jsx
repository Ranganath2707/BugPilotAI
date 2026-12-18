
import { useLocation } from 'react-router-dom'
import { Menu, ShieldCheck } from 'lucide-react'

import { navigation } from '../../constants/navigation'

function Header({ onMenuClick }) {
  const location = useLocation()

  const currentPage = navigation.find(
    (item) => item.path === location.pathname
  )

  return (
    <header className="sticky top-0 z-30 flex h-20 items-center justify-between border-b border-border bg-sidebar/95 px-4 backdrop-blur-xl sm:px-6">

      <div className="flex items-center gap-4">

        <button
          onClick={onMenuClick}
          aria-label="Toggle navigation"
          className="rounded-lg p-2 text-text-secondary hover:bg-panel hover:text-white"
        >
          <Menu size={23} />
        </button>

        <div>
          <h2 className="text-lg font-semibold">
            {currentPage?.name || 'BugPilot AI'}
          </h2>

          <p className="hidden text-xs text-text-secondary sm:block">
            Intelligent Software Testing Platform
          </p>
        </div>

      </div>

      <div className="flex items-center gap-4">

        <div className="hidden items-center gap-2 rounded-lg border border-border bg-panel px-3 py-2 sm:flex">
          <ShieldCheck
            size={16}
            className="text-brand-light"
          />

          <span className="text-xs text-text-secondary">
            Local Workspace
          </span>
        </div>

        <div className="flex items-center gap-3">

          <div className="flex h-10 w-10 items-center justify-center rounded-xl bg-brand/20 font-semibold text-brand-light">
            R
          </div>

          <div className="hidden md:block">
            <p className="text-sm font-medium">
              Ranganath
            </p>

            <p className="text-xs text-text-secondary">
              Local Developer
            </p>
          </div>

        </div>

      </div>

    </header>
  )
}

export default Header
