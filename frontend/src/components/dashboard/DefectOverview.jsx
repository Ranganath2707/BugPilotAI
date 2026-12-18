
import { Link } from 'react-router-dom'
import { ArrowUpRight, Bug } from 'lucide-react'

const statuses = [
  {
    key: 'PENDING_REVIEW',
    label: 'Pending Review',
    color: '#f59e0b',
  },
  {
    key: 'NEW',
    label: 'New',
    color: '#38bdf8',
  },
  {
    key: 'ASSIGNED',
    label: 'Assigned',
    color: '#818cf8',
  },
  {
    key: 'IN_PROGRESS',
    label: 'In Progress',
    color: '#a855f7',
  },
  {
    key: 'FIXED',
    label: 'Fixed',
    color: '#14b8a6',
  },
  {
    key: 'RETEST',
    label: 'Retest',
    color: '#f97316',
  },
  {
    key: 'REOPENED',
    label: 'Reopened',
    color: '#ec4899',
  },
  {
    key: 'CLOSED',
    label: 'Closed',
    color: '#22c55e',
  },
  {
    key: 'REJECTED',
    label: 'Rejected',
    color: '#94a3b8',
  },
]

function DefectOverview({ defects }) {
  const distribution =
    defects.status_distribution || {}

  return (
    <section className="rounded-2xl border border-border bg-panel p-6">

      <div className="flex flex-wrap items-center justify-between gap-4">

        <div className="flex items-center gap-3">

          <div className="rounded-xl bg-danger/10 p-3">
            <Bug
              size={24}
              className="text-danger"
            />
          </div>

          <div>
            <h2 className="text-lg font-semibold">
              Defect Lifecycle Overview
            </h2>

            <p className="text-sm text-text-secondary">
              {defects.total_records} recorded defect drafts and issues
            </p>
          </div>

        </div>

        <Link
          to="/defects"
          className="flex items-center gap-2 text-sm font-medium text-brand-light hover:text-white"
        >
          View Defects
          <ArrowUpRight size={16} />
        </Link>

      </div>

      <div className="mt-6 grid grid-cols-2 gap-3 md:grid-cols-3 xl:grid-cols-5">

        {statuses.map((status) => (
          <div
            key={status.key}
            className="rounded-xl border border-border bg-sidebar p-4"
          >
            <div className="flex items-center gap-2">

              <span
                className="h-2 w-2 shrink-0 rounded-full"
                style={{
                  backgroundColor: status.color,
                }}
              />

              <p className="text-xs text-text-secondary">
                {status.label}
              </p>

            </div>

            <p
              className="mt-3 text-2xl font-bold"
              style={{ color: status.color }}
            >
              {distribution[status.key] ?? 0}
            </p>

          </div>
        ))}

      </div>

    </section>
  )
}

export default DefectOverview
