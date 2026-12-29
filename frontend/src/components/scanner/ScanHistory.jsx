
import { useState } from 'react'

import {
  History,
  Search,
  RefreshCw,
  LoaderCircle,
  AlertCircle,
  Globe,
  Eye,
} from 'lucide-react'

function ScanHistory({
  reports = [],
  loading,
  error,
  scanning,
  reportLoading,
  selectedScanId,
  onSelect,
  onRefresh,
}) {
  const [search, setSearch] = useState('')

  const filteredReports = reports.filter(
    (report) => {
      const query = search.trim().toLowerCase()

      return [
        report.page_title,
        report.website_url,
        report.scan_id,
      ].some((value) =>
        String(value || '')
          .toLowerCase()
          .includes(query)
      )
    }
  )

  return (
    <section className="rounded-2xl border border-border bg-panel p-6">

      <div className="flex items-center justify-between gap-3">

        <div className="flex items-center gap-3">

          <div className="rounded-xl bg-brand/15 p-3 text-brand-light">
            <History size={24} />
          </div>

          <div>
            <h2 className="text-lg font-semibold">
              Scan History
            </h2>

            <p className="mt-1 text-xs text-text-secondary">
              {reports.length} historical scan reports
            </p>
          </div>

        </div>

        <button
          onClick={onRefresh}
          disabled={loading || scanning}
          aria-label="Refresh scan history"
          className="rounded-lg bg-sidebar p-3 text-text-secondary hover:text-brand-light"
        >
          <RefreshCw
            size={18}
            className={loading ? 'animate-spin' : ''}
          />
        </button>

      </div>

      <div className="relative mt-5">

        <Search
          size={17}
          className="absolute left-3 top-1/2 -translate-y-1/2 text-text-secondary"
        />

        <input
          type="search"
          aria-label="Search scan history"
          value={search}
          onChange={(event) =>
            setSearch(event.target.value)
          }
          placeholder="Search scan reports..."
          className="w-full rounded-xl border border-border bg-sidebar py-3 pl-10 pr-4 text-sm outline-none focus:border-brand"
        />

      </div>

      <p className="mt-3 text-xs text-text-secondary">
        Global scan history — reports are not
        currently filtered by project.
      </p>

      {error && (
        <div
          role="alert"
          className="mt-4 flex items-start gap-2 rounded-xl bg-danger/10 p-3 text-sm text-danger"
        >
          <AlertCircle
            size={18}
            className="shrink-0"
          />

          {error}
        </div>
      )}

      {loading && reports.length === 0 && (
        <div className="flex flex-col items-center py-10">

          <LoaderCircle
            size={28}
            className="animate-spin text-brand-light"
          />

          <p className="mt-3 text-xs text-text-secondary">
            Loading scan history...
          </p>

        </div>
      )}

      {!loading &&
        !error &&
        filteredReports.length === 0 && (
          <div className="py-10 text-center text-sm text-text-secondary">
            No matching scan reports found.
          </div>
        )}

      <div className="mt-4 max-h-[480px] space-y-3 overflow-y-auto pr-1">

        {filteredReports.map((report) => {
          const selected =
            selectedScanId === report.scan_id

          return (
            <article
              key={report.scan_id}
              className={`rounded-xl border p-4 ${
                selected
                  ? 'border-brand bg-brand/5'
                  : 'border-border bg-sidebar'
              }`}
            >

              <div className="flex items-start gap-3">

                <Globe
                  size={20}
                  className="mt-1 shrink-0 text-brand-light"
                />

                <div className="min-w-0 flex-1">

                  <h3 className="break-words text-sm font-semibold">
                    {report.page_title}
                  </h3>

                  <p
                    title={report.website_url}
                    className="mt-1 truncate text-xs text-text-secondary"
                  >
                    {report.website_url}
                  </p>

                  <p className="mt-2 text-xs text-text-secondary">
                    {new Date(
                      report.scan_date
                    ).toLocaleString('en-IN')}
                  </p>

                </div>

              </div>

              <div className="mt-4 flex flex-wrap items-center gap-2">

                <span className="rounded-lg bg-brand/10 px-2 py-1 text-xs text-brand-light">
                  {report.summary?.total_elements ?? '—'} elements
                </span>

                <span className="rounded-lg bg-success/10 px-2 py-1 text-xs text-success">
                  {report.summary?.locator_coverage_percentage ?? '—'}% coverage
                </span>

              </div>

              <button
                disabled={scanning || reportLoading}
                onClick={() =>
                  onSelect(report.scan_id)
                }
                className="mt-4 flex w-full items-center justify-center gap-2 rounded-lg border border-border py-2.5 text-xs font-medium text-brand-light hover:border-brand"
              >
                <Eye size={16} />

                {selected
                  ? 'Selected Report'
                  : 'View Scan Report'}

              </button>

            </article>
          )
        })}

      </div>

    </section>
  )
}

export default ScanHistory
