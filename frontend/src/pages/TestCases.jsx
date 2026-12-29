
import {
  ClipboardCheck,
  Bot,
  User,
  Clock,
  CheckCircle2,
  Search,
  RefreshCw,
  Eye,
  X,
  AlertCircle,
  ChevronLeft,
  ChevronRight,
  LoaderCircle,
} from 'lucide-react'

import { useProjects } from '../hooks/useProjects'
import { useTestCases } from '../hooks/useTestCases'


const INPUT_STYLE =
  'w-full rounded-lg border border-border bg-sidebar px-3 py-2.5 text-sm outline-none focus:border-brand'


function StatusBadge({ value }) {

  const colors = {
    APPROVED: 'bg-success/10 text-success',
    PENDING: 'bg-warning/10 text-warning',
    REJECTED: 'bg-danger/10 text-danger',
    High: 'bg-danger/10 text-danger',
    Medium: 'bg-warning/10 text-warning',
    Low: 'bg-info/10 text-info',
    Positive: 'bg-success/10 text-success',
    Negative: 'bg-brand/10 text-brand-light',
  }

  return (
    <span
      className={`inline-flex rounded-full px-2.5 py-1 text-xs font-medium ${
        colors[value] || 'bg-sidebar text-text-secondary'
      }`}
    >
      {value}
    </span>
  )
}


function StatCard({ title, value, icon: Icon, color }) {

  return (
    <div className="rounded-2xl border border-border bg-panel p-5">

      <div className="flex items-center justify-between gap-3">

        <div>

          <p className="text-xs text-text-secondary">
            {title}
          </p>

          <p className="mt-2 text-2xl font-bold">
            {value ?? '—'}
          </p>

        </div>

        <div className={`rounded-xl bg-sidebar p-3 ${color}`}>
          <Icon size={23} />
        </div>

      </div>

    </div>
  )
}


function FilterSelect({
  label,
  value,
  options,
  onChange,
}) {

  return (
    <label className="space-y-2">

      <span className="text-xs text-text-secondary">
        {label}
      </span>

      <select
        value={value}
        onChange={(event) => onChange(event.target.value)}
        className={INPUT_STYLE}
      >

        {options.map((option) => (
          <option
            key={option.value}
            value={option.value}
          >
            {option.label}
          </option>
        ))}

      </select>

    </label>
  )
}


function DetailSection({ title, children }) {

  return (
    <section className="space-y-3 rounded-xl border border-border bg-sidebar p-4">

      <h3 className="text-sm font-semibold text-brand-light">
        {title}
      </h3>

      {children}

    </section>
  )
}


function TestCaseDetails({
  selectedCase,
  loading,
  error,
  onClose,
}) {

  return (
    <div className="fixed inset-0 z-50 flex items-center justify-center bg-black/70 p-4 backdrop-blur-sm">

      <div
        role="dialog"
        aria-modal="true"
        aria-label="Test case details"
        className="max-h-[90vh] w-full max-w-4xl overflow-y-auto rounded-2xl border border-border bg-panel"
      >

        <header className="sticky top-0 z-10 flex items-center justify-between border-b border-border bg-panel p-5">

          <div>
            <h2 className="text-lg font-bold">
              Test Case Details
            </h2>

            <p className="mt-1 text-xs text-text-secondary">
              {selectedCase?.test_case_id || 'Testing artifact'}
            </p>
          </div>

          <button
            type="button"
            aria-label="Close details"
            onClick={onClose}
            className="rounded-lg p-2 hover:bg-panel-hover"
          >
            <X size={22} />
          </button>

        </header>

        <div className="space-y-5 p-5">

          {loading && (
            <div className="flex items-center justify-center gap-3 py-12">
              <LoaderCircle className="animate-spin text-brand-light" />
              Loading test case...
            </div>
          )}

          {error && (
            <p className="rounded-lg bg-danger/10 p-4 text-danger">
              {error}
            </p>
          )}

          {selectedCase && (
            <>

              <h2 className="text-xl font-bold">
                {selectedCase.title}
              </h2>

              <div className="flex flex-wrap gap-2">

                <StatusBadge value={selectedCase.test_type} />

                <StatusBadge value={selectedCase.priority} />

                <StatusBadge value={selectedCase.approval_status} />

                <span className="rounded-full bg-brand/10 px-3 py-1 text-xs text-brand-light">
                  {selectedCase.automation_supported
                    ? 'Automation Ready'
                    : 'Manual Only'}
                </span>

              </div>

              <DetailSection title="General Information">

                <div className="grid gap-4 text-sm sm:grid-cols-2">

                  {[
                    ['Project', selectedCase.project_name],
                    ['Scenario ID', selectedCase.scenario_id],
                    ['Scenario', selectedCase.scenario_title],
                    ['Technique', selectedCase.technique],
                    ['Website', selectedCase.website_url],
                    ['Generation ID', selectedCase.generation_id],
                  ].map(([label, value]) => (

                    <div key={label}>

                      <p className="text-xs text-text-secondary">
                        {label}
                      </p>

                      <p className="mt-1 break-all">
                        {value || '—'}
                      </p>

                    </div>

                  ))}

                </div>

              </DetailSection>


              <DetailSection title="Preconditions">

                <ul className="list-disc space-y-2 pl-5 text-sm">

                  {selectedCase.preconditions.map((item, index) => (
                    <li key={index}>{item}</li>
                  ))}

                </ul>

                {!selectedCase.preconditions.length && (
                  <p className="text-sm text-text-secondary">
                    No preconditions specified.
                  </p>
                )}

              </DetailSection>


              <DetailSection title="Test Data">

                <pre className="overflow-x-auto whitespace-pre-wrap break-all rounded-lg bg-app-bg p-3 text-xs">
                  {JSON.stringify(selectedCase.test_data, null, 2)}
                </pre>

              </DetailSection>


              <DetailSection title="Manual Test Steps">

                <ol className="space-y-3">

                  {selectedCase.manual_steps.map((step, index) => (

                    <li
                      key={index}
                      className="flex items-start gap-3 text-sm"
                    >

                      <span className="flex h-7 w-7 shrink-0 items-center justify-center rounded-lg bg-brand/15 text-xs text-brand-light">
                        {index + 1}
                      </span>

                      <span className="pt-1">{step}</span>

                    </li>

                  ))}

                </ol>

              </DetailSection>


              <DetailSection title="Automation Steps">

                {selectedCase.automation_steps.length === 0 ? (

                  <p className="text-sm text-text-secondary">
                    No automation steps available.
                  </p>

                ) : (

                  <div className="space-y-3">

                    {selectedCase.automation_steps.map((step, index) => (

                      <div
                        key={index}
                        className="rounded-lg border border-border bg-app-bg p-3"
                      >

                        <p className="mb-2 text-xs font-semibold text-brand-light">
                          Step {index + 1}: {step.action}
                        </p>

                        <pre className="overflow-x-auto whitespace-pre-wrap break-all text-xs">
                          {JSON.stringify(step, null, 2)}
                        </pre>

                      </div>

                    ))}

                  </div>

                )}

              </DetailSection>


              <DetailSection title="Expected Result">

                <p className="text-sm leading-relaxed">
                  {selectedCase.expected_result}
                </p>

              </DetailSection>


              <DetailSection title="Review Information">

                <StatusBadge value={selectedCase.approval_status} />

                <div className="space-y-2 text-sm">

                  <p>
                    Reviewed by: {selectedCase.reviewed_by || 'Not reviewed'}
                  </p>

                  <p>
                    Comments: {selectedCase.review_comments || 'None'}
                  </p>

                  <p>
                    Reviewed at: {
                      selectedCase.reviewed_at
                        ? new Date(selectedCase.reviewed_at).toLocaleString()
                        : 'Not reviewed'
                    }
                  </p>

                </div>

              </DetailSection>

            </>
          )}

        </div>

        <footer className="flex justify-end border-t border-border p-5">

          <button
            type="button"
            onClick={onClose}
            className="rounded-lg bg-brand px-5 py-2.5 text-sm font-medium text-white hover:bg-brand-dark"
          >
            Close
          </button>

        </footer>

      </div>

    </div>
  )
}


function TestCases() {

  const {
    projects,
    loading: projectsLoading,
    error: projectsError,
  } = useProjects()

  const {
    filters,
    result,
    testCases,
    statistics,
    selectedCase,
    loading,
    statisticsLoading,
    detailLoading,
    error,
    statisticsError,
    detailError,
    updateFilters,
    changePage,
    resetFilters,
    refresh,
    openTestCase,
    closeTestCase,
  } = useTestCases()


  const projectOptions = [
    { value: '', label: 'All Projects' },

    ...projects.map((project) => ({
      value: String(project.id),
      label: project.project_name,
    })),
  ]


  const showDetails =
    detailLoading ||
    Boolean(selectedCase) ||
    Boolean(detailError)


  return (
    <div className="space-y-6">

      {/* Header */}

      <header className="flex flex-wrap items-center justify-between gap-4">

        <div className="flex items-center gap-4">

          <div className="rounded-2xl bg-brand/15 p-4 text-brand-light">
            <ClipboardCheck size={30} />
          </div>

          <div>

            <h1 className="text-2xl font-bold">
              Test Case Management
            </h1>

            <p className="mt-1 text-sm text-text-secondary">
              Browse, search and inspect generated test cases.
            </p>

          </div>

        </div>

        <button
          type="button"
          onClick={refresh}
          disabled={loading || statisticsLoading}
          className="flex items-center gap-2 rounded-lg border border-border bg-panel px-4 py-2.5 text-sm hover:bg-panel-hover disabled:opacity-50"
        >

          <RefreshCw
            size={17}
            className={loading ? 'animate-spin' : ''}
          />

          Refresh

        </button>

      </header>


      {/* Errors */}

      {(projectsError || statisticsError || error) && (

        <div
          role="alert"
          className="space-y-2 rounded-xl border border-danger/30 bg-danger/10 p-4 text-sm"
        >

          <div className="flex items-center gap-2 font-semibold text-danger">
            <AlertCircle size={20} />
            Unable to load some records
          </div>

          {projectsError && <p>{projectsError}</p>}
          {statisticsError && <p>{statisticsError}</p>}
          {error && <p>{error}</p>}

        </div>

      )}


      {/* Statistics */}

      <div className="grid gap-4 sm:grid-cols-2 xl:grid-cols-5">

        <StatCard
          title="Total Test Cases"
          value={statistics?.total_test_cases}
          icon={ClipboardCheck}
          color="text-brand-light"
        />

        <StatCard
          title="Automation Ready"
          value={statistics?.automation_ready}
          icon={Bot}
          color="text-success"
        />

        <StatCard
          title="Manual Only"
          value={statistics?.manual_only}
          icon={User}
          color="text-info"
        />

        <StatCard
          title="Pending Review"
          value={statistics?.pending_review}
          icon={Clock}
          color="text-warning"
        />

        <StatCard
          title="Approved"
          value={statistics?.approved}
          icon={CheckCircle2}
          color="text-success"
        />

      </div>


      {/* Automation readiness */}

      <section className="rounded-2xl border border-border bg-panel p-5">

        <div className="flex items-center justify-between">

          <h2 className="text-sm font-semibold">
            Automation Readiness
          </h2>

          <span className="text-lg font-bold text-brand-light">
            {statistics
              ? `${statistics.automation_percentage}%`
              : '—'}
          </span>

        </div>

        <div className="mt-4 h-3 overflow-hidden rounded-full bg-sidebar">

          <div
            className="h-full rounded-full bg-brand transition-all"
            style={{
              width: `${statistics?.automation_percentage || 0}%`,
            }}
          />

        </div>

        <p className="mt-3 text-xs text-text-secondary">
          Automation readiness does not represent execution success.
          Statistics reflect the selected project and generation.
        </p>

      </section>


      {/* Search and filters */}

      <section className="space-y-4 rounded-2xl border border-border bg-panel p-5">

        <div className="flex items-center justify-between">

          <h2 className="font-semibold">
            Search and Filters
          </h2>

          <button
            type="button"
            onClick={resetFilters}
            className="text-xs text-brand-light hover:underline"
          >
            Clear Filters
          </button>

        </div>

        <div className="relative">

          <Search
            size={18}
            className="absolute left-3 top-3 text-text-secondary"
          />

          <input
            type="search"
            aria-label="Search test cases"
            value={filters.search}
            maxLength={200}
            onChange={(event) => updateFilters({
              search: event.target.value,
            })}
            placeholder="Search test case ID, scenario ID or title..."
            className={`${INPUT_STYLE} pl-10`}
          />

        </div>

        <div className="grid gap-4 sm:grid-cols-2 xl:grid-cols-3">

          <FilterSelect
            label={projectsLoading ? 'Loading Projects...' : 'Project'}
            value={filters.project_id}
            options={projectOptions}
            onChange={(value) => updateFilters({
              project_id: value,
            })}
          />

          <FilterSelect
            label="Priority"
            value={filters.priority}
            options={[
              { value: '', label: 'All Priorities' },
              { value: 'High', label: 'High' },
              { value: 'Medium', label: 'Medium' },
              { value: 'Low', label: 'Low' },
            ]}
            onChange={(value) => updateFilters({
              priority: value,
            })}
          />

          <FilterSelect
            label="Test Type"
            value={filters.test_type}
            options={[
              { value: '', label: 'All Types' },
              { value: 'Positive', label: 'Positive' },
              { value: 'Negative', label: 'Negative' },
            ]}
            onChange={(value) => updateFilters({
              test_type: value,
            })}
          />

          <FilterSelect
            label="Approval Status"
            value={filters.approval_status}
            options={[
              { value: '', label: 'All Statuses' },
              { value: 'PENDING', label: 'Pending' },
              { value: 'APPROVED', label: 'Approved' },
              { value: 'REJECTED', label: 'Rejected' },
            ]}
            onChange={(value) => updateFilters({
              approval_status: value,
            })}
          />

          <FilterSelect
            label="Automation Mode"
            value={filters.automation_supported}
            options={[
              { value: '', label: 'All Modes' },
              { value: 'true', label: 'Automation Ready' },
              { value: 'false', label: 'Manual Only' },
            ]}
            onChange={(value) => updateFilters({
              automation_supported: value,
            })}
          />

          <label className="space-y-2">

            <span className="text-xs text-text-secondary">
              Generation ID
            </span>

            <input
              value={filters.generation_id}
              maxLength={100}
              placeholder="All generations"
              className={INPUT_STYLE}
              onChange={(event) => updateFilters({
                generation_id: event.target.value,
              })}
            />

          </label>

        </div>

      </section>


      {/* Test case table */}

      <section className="overflow-hidden rounded-2xl border border-border bg-panel">

        <div className="flex flex-wrap items-center justify-between gap-3 border-b border-border p-5">

          <div>

            <h2 className="font-semibold">
              Test Cases
            </h2>

            <p className="mt-1 text-xs text-text-secondary">
              {loading
                ? 'Loading records...'
                : `${result?.total || 0} matching records`}
            </p>

          </div>

          <select
            aria-label="Records per page"
            value={filters.page_size}
            onChange={(event) => updateFilters({
              page_size: Number(event.target.value),
            })}
            className="rounded-lg border border-border bg-sidebar px-3 py-2 text-sm"
          >
            <option value={10}>10 per page</option>
            <option value={20}>20 per page</option>
            <option value={50}>50 per page</option>
          </select>

        </div>


        {loading ? (

          <div className="flex items-center justify-center gap-3 py-16 text-sm">

            <LoaderCircle
              size={22}
              className="animate-spin text-brand-light"
            />

            Loading test cases...

          </div>

        ) : testCases.length === 0 ? (

          <div className="py-16 text-center">

            <ClipboardCheck
              size={40}
              className="mx-auto text-text-secondary"
            />

            <h3 className="mt-3 font-semibold">
              No test cases found
            </h3>

            <p className="mt-2 text-sm text-text-secondary">
              Try changing the search or filters.
            </p>

          </div>

        ) : (

          <div className="overflow-x-auto">

            <table className="w-full min-w-[1000px] text-left text-sm">

              <thead className="bg-sidebar text-xs text-text-secondary">

                <tr>

                  {[
                    'Case ID',
                    'Title',
                    'Project',
                    'Type',
                    'Priority',
                    'Automation',
                    'Approval',
                    'Action',
                  ].map((heading) => (

                    <th
                      key={heading}
                      className="px-4 py-4 font-medium"
                    >
                      {heading}
                    </th>

                  ))}

                </tr>

              </thead>

              <tbody>

                {testCases.map((testCase) => (

                  <tr
                    key={testCase.id}
                    className="border-t border-border hover:bg-panel-hover"
                  >

                    <td className="whitespace-nowrap px-4 py-4 font-mono text-xs text-brand-light">

                      {testCase.test_case_id}

                      <p className="mt-1 text-text-secondary">
                        {testCase.scenario_id}
                      </p>

                    </td>

                    <td className="min-w-[220px] px-4 py-4">
                      {testCase.title}
                    </td>

                    <td className="px-4 py-4 text-xs text-text-secondary">
                      {testCase.project_name}
                    </td>

                    <td className="px-4 py-4">
                      <StatusBadge value={testCase.test_type} />
                    </td>

                    <td className="px-4 py-4">
                      <StatusBadge value={testCase.priority} />
                    </td>

                    <td className="px-4 py-4">

                      {testCase.automation_supported ? (

                        <span className="flex items-center gap-2 text-xs text-success">
                          <Bot size={16} />
                          Ready
                        </span>

                      ) : (

                        <span className="flex items-center gap-2 text-xs text-warning">
                          <User size={16} />
                          Manual
                        </span>

                      )}

                    </td>

                    <td className="px-4 py-4">
                      <StatusBadge value={testCase.approval_status} />
                    </td>

                    <td className="px-4 py-4">

                      <button
                        type="button"
                        onClick={() => openTestCase(testCase.id)}
                        className="flex items-center gap-2 rounded-lg bg-brand/10 px-3 py-2 text-xs text-brand-light hover:bg-brand/20"
                      >

                        <Eye size={16} />
                        View

                      </button>

                    </td>

                  </tr>

                ))}

              </tbody>

            </table>

          </div>

        )}


        {/* Pagination */}

        <footer className="flex flex-wrap items-center justify-between gap-4 border-t border-border p-5">

          <p className="text-xs text-text-secondary">

            Page {result?.total_pages ? result.page : 0}
            {' '}of {result?.total_pages || 0}

          </p>

          <div className="flex items-center gap-3">

            <button
              type="button"
              disabled={loading || !result?.has_previous}
              onClick={() => changePage(filters.page - 1)}
              className="flex items-center gap-1 rounded-lg border border-border px-3 py-2 text-xs hover:bg-panel-hover disabled:opacity-40"
            >

              <ChevronLeft size={16} />
              Previous

            </button>

            <button
              type="button"
              disabled={loading || !result?.has_next}
              onClick={() => changePage(filters.page + 1)}
              className="flex items-center gap-1 rounded-lg border border-border px-3 py-2 text-xs hover:bg-panel-hover disabled:opacity-40"
            >

              Next
              <ChevronRight size={16} />

            </button>

          </div>

        </footer>

      </section>


      {/* Details dialog */}

      {showDetails && (

        <TestCaseDetails
          selectedCase={selectedCase}
          loading={detailLoading}
          error={detailError}
          onClose={closeTestCase}
        />

      )}

    </div>
  )
}


export default TestCases
