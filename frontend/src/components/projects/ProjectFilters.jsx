
import {
  Search,
  SlidersHorizontal,
  X,
} from 'lucide-react'

function ProjectFilters({
  search,
  status,
  onSearchChange,
  onStatusChange,
  resultCount,
}) {
  return (
    <section className="rounded-2xl border border-border bg-panel p-4">

      <div className="flex flex-col gap-3 md:flex-row">

        <div className="relative flex-1">

          <Search
            size={19}
            className="absolute left-3 top-1/2 -translate-y-1/2 text-text-secondary"
          />

          <input
            type="search"
            aria-label="Search projects"
            value={search}
            onChange={(event) =>
              onSearchChange(event.target.value)
            }
            placeholder="Search projects by name or description..."
            className="w-full rounded-xl border border-border bg-sidebar py-3 pl-10 pr-10 text-sm outline-none focus:border-brand"
          />

          {search && (
            <button
              aria-label="Clear search"
              onClick={() => onSearchChange('')}
              className="absolute right-3 top-1/2 -translate-y-1/2 text-text-secondary"
            >
              <X size={17} />
            </button>
          )}

        </div>

        <div className="flex items-center gap-2 rounded-xl border border-border bg-sidebar px-3">

          <SlidersHorizontal
            size={17}
            className="text-brand-light"
          />

          <select
            aria-label="Filter projects by status"
            value={status}
            onChange={(event) =>
              onStatusChange(event.target.value)
            }
            className="w-full bg-transparent py-3 text-sm outline-none"
          >
            <option value="ALL">
              All Statuses
            </option>

            <option value="ACTIVE">
              Active
            </option>

            <option value="INACTIVE">
              Inactive
            </option>

            <option value="ARCHIVED">
              Archived
            </option>

          </select>

        </div>

      </div>

      <div className="mt-3 flex items-center justify-between">

        <p className="text-xs text-text-secondary">
          Showing {resultCount}{' '}
          {resultCount === 1 ? 'project' : 'projects'}
        </p>

        {(search || status !== 'ALL') && (
          <button
            onClick={() => {
              onSearchChange('')
              onStatusChange('ALL')
            }}
            className="text-xs text-brand-light hover:text-white"
          >
            Clear Filters
          </button>
        )}

      </div>

    </section>
  )
}

export default ProjectFilters
