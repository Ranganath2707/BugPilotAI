
import {
  FolderKanban,
  ClipboardList,
  PlayCircle,
  Bug,
  Sparkles,
  Globe,
  ShieldCheck,
  RefreshCw,
  AlertCircle,
  LoaderCircle,
  Activity,
} from 'lucide-react'

import { useDashboard } from '../hooks/useDashboard'

import MetricCard from '../components/dashboard/MetricCard'
import ExecutionChart from '../components/dashboard/ExecutionChart'
import ApprovalChart from '../components/dashboard/ApprovalChart'
import DefectOverview from '../components/dashboard/DefectOverview'
import ScenarioChart from '../components/dashboard/ScenarioChart'

function Dashboard() {
  const {
    data,
    loading,
    error,
    lastUpdated,
    refresh,
  } = useDashboard()

  if (loading && !data) {
    return (
      <div className="flex min-h-[65vh] flex-col items-center justify-center">

        <LoaderCircle
          size={44}
          className="animate-spin text-brand-light"
        />

        <p className="mt-4 text-text-secondary">
          Loading dashboard statistics...
        </p>

      </div>
    )
  }

  if (error && !data) {
    return (
      <div className="rounded-2xl border border-danger/30 bg-panel p-10 text-center">

        <AlertCircle
          size={44}
          className="mx-auto text-danger"
        />

        <h2 className="mt-4 text-xl font-semibold">
          Unable to load dashboard
        </h2>

        <p className="mt-3 text-text-secondary">
          {error}
        </p>

        <button
          onClick={refresh}
          className="mt-6 rounded-xl bg-brand px-6 py-3 font-medium text-white"
        >
          Try Again
        </button>

      </div>
    )
  }

  if (!data) return null

  const {
    projects,
    website_scans: scans,
    test_scenarios: scenarios,
    test_cases: testCases,
    executions,
    defects,
    evidence,
  } = data

  const metrics = [
    {
      title: 'Total Projects',
      value: projects.total,
      description:
        `${projects.active} active · ${projects.archived} archived`,
      icon: FolderKanban,
      color: '#c084fc',
    },
    {
      title: 'Website Scans',
      value: scans.total,
      description: 'Stored website scan records',
      icon: Globe,
      color: '#38bdf8',
    },
    {
      title: 'Test Scenarios',
      value: scenarios.total,
      description: 'AI-generated scenarios',
      icon: Sparkles,
      color: '#818cf8',
    },
    {
      title: 'Test Cases',
      value: testCases.total,
      description:
        `${testCases.approved} approved · ${testCases.pending} pending`,
      icon: ClipboardList,
      color: '#22c55e',
    },
    {
      title: 'Execution Runs',
      value: executions.total_runs,
      description:
        `${executions.total_results} execution results`,
      icon: PlayCircle,
      color: '#a855f7',
    },
    {
      title: 'Pass Rate',
      value: executions.total_results
        ? `${Number(executions.pass_percentage).toFixed(2)}%`
        : '—',
      description:
        `${executions.passed} passed · ${executions.failed} failed`,
      icon: Activity,
      color: '#14b8a6',
    },
    {
      title: 'Defect Records',
      value: defects.total_records,
      description: 'Includes unconfirmed and rejected drafts',
      icon: Bug,
      color: '#ef4444',
    },
    {
      title: 'Evidence Records',
      value: evidence.total,
      description:
        `${evidence.recorded_as_verified} recorded as verified`,
      icon: ShieldCheck,
      color: '#f59e0b',
    },
  ]

  return (
    <div className="space-y-6">

      {/* Dashboard heading */}

      <div className="flex flex-wrap items-center justify-between gap-4">

        <div>
          <h1 className="text-3xl font-bold tracking-tight">
            Testing Overview
          </h1>

          <p className="mt-2 text-text-secondary">
            Monitor your software quality and AI-powered testing operations.
          </p>
        </div>

        <button
          onClick={refresh}
          disabled={loading}
          className="flex items-center gap-2 rounded-xl border border-brand/30 bg-brand/10 px-4 py-3 text-sm font-medium text-brand-light transition-colors hover:bg-brand/20"
        >
          <RefreshCw
            size={18}
            className={loading ? 'animate-spin' : ''}
          />

          {loading ? 'Refreshing...' : 'Refresh'}
        </button>

      </div>

      {/* Database status */}

      <div className="flex flex-wrap items-center justify-between gap-3 rounded-xl border border-border bg-sidebar px-4 py-3">

        <div className="flex items-center gap-2">

          <span
            className={`h-2.5 w-2.5 rounded-full ${
              error
                ? 'bg-danger'
                : loading
                  ? 'bg-warning'
                  : 'bg-success'
            }`}
          />

          <span className="text-sm text-text-secondary">
            {error
              ? 'Refresh failed — showing previous data'
              : loading
                ? 'Updating statistics'
                : 'Database statistics loaded'}
          </span>

        </div>

        <p className="text-xs text-text-secondary">
          Last updated:{' '}
          {lastUpdated
            ? lastUpdated.toLocaleTimeString()
            : '—'}
        </p>

      </div>

      {error && (
        <div className="rounded-xl border border-danger/30 bg-danger/5 p-4 text-sm text-danger">
          {error}
        </div>
      )}

      {/* Metric cards */}

      <div className="grid grid-cols-1 gap-4 sm:grid-cols-2 xl:grid-cols-4">

        {metrics.map((metric, index) => (
          <MetricCard
            key={metric.title}
            {...metric}
            index={index}
          />
        ))}

      </div>

      {/* Main analytics */}

      <div className="grid grid-cols-1 gap-6 xl:grid-cols-2">

        <ExecutionChart
          executions={executions}
        />

        <ApprovalChart
          testCases={testCases}
        />

      </div>

      {/* Additional analytics */}

      <div className="grid grid-cols-1 gap-6 xl:grid-cols-2">

        <ScenarioChart
          scenarios={scenarios}
        />

        <section className="rounded-2xl border border-border bg-panel p-6">

          <h2 className="text-lg font-semibold">
            Defect Severity Distribution
          </h2>

          <p className="mt-1 text-sm text-text-secondary">
            Recorded severity classifications
          </p>

          <div className="mt-6 space-y-5">

            {Object.entries(
              defects.severity_distribution || {}
            ).map(([name, value]) => (
              <div key={name}>

                <div className="mb-2 flex justify-between text-sm">
                  <span className="text-text-secondary">
                    {name}
                  </span>

                  <span className="font-semibold">
                    {value}
                  </span>
                </div>

                <div className="h-3 overflow-hidden rounded-full bg-sidebar">

                  <div
                    className="h-full rounded-full bg-brand"
                    style={{
                      width: `${
                        defects.total_records
                          ? value /
                            defects.total_records *
                            100
                          : 0
                      }%`,
                    }}
                  />

                </div>

              </div>
            ))}

            {!defects.total_records && (
              <p className="text-text-secondary">
                No defect records available.
              </p>
            )}

          </div>

        </section>

      </div>

      {/* Defect lifecycle */}

      <DefectOverview defects={defects} />

      <footer className="border-t border-border py-4 text-center text-xs text-text-secondary">
        BugPilot AI · Intelligent Software Testing and Documentation Platform
      </footer>

    </div>
  )
}

export default Dashboard
