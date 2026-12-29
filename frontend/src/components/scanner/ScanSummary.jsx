
import {
  Layers,
  Crosshair,
  Eye,
  EyeOff,
  ClipboardList,
  ShieldCheck,
  AlertCircle,
  CheckCircle2,
  Zap,
} from 'lucide-react'

import MetricCard from '../dashboard/MetricCard'

function ScanSummary({ summary }) {
  if (!summary) return null

  const metrics = [
    {
      title: 'Detected Elements',
      value: summary.total_elements,
      description: 'Discovered HTML elements',
      icon: Layers,
      color: '#c084fc',
    },
    {
      title: 'Valid Locators',
      value: summary.valid_locators,
      description: 'Validated element selectors',
      icon: Crosshair,
      color: '#22c55e',
    },
    {
      title: 'Invalid Locators',
      value: summary.invalid_locators,
      description: 'Selectors requiring attention',
      icon: AlertCircle,
      color: '#ef4444',
    },
    {
      title: 'Visible Elements',
      value: summary.visible_elements,
      description: 'Visible during scanning',
      icon: Eye,
      color: '#38bdf8',
    },
    {
      title: 'Hidden Elements',
      value: Math.max(
        0,
        summary.total_elements -
          summary.visible_elements
      ),
      description: 'Detected but not visible',
      icon: EyeOff,
      color: '#94a3b8',
    },
    {
      title: 'Enabled Elements',
      value: summary.enabled_elements,
      description: 'Enabled during scanning',
      icon: Zap,
      color: '#f59e0b',
    },
    {
      title: 'Required Fields',
      value: summary.required_fields,
      description: 'Mandatory input fields',
      icon: ShieldCheck,
      color: '#ec4899',
    },
    {
      title: 'Detected Forms',
      value: summary.total_forms,
      description: 'Discovered HTML forms',
      icon: ClipboardList,
      color: '#818cf8',
    },
  ]

  const coverage = Math.min(
    100,
    Math.max(
      0,
      Number(summary.locator_coverage_percentage) || 0
    )
  )

  return (
    <section className="space-y-5">

      <div>
        <h2 className="text-xl font-semibold">
          Scan Summary
        </h2>

        <p className="mt-1 text-sm text-text-secondary">
          Website inspection and locator validation results.
        </p>
      </div>

      <div className="grid grid-cols-1 gap-4 sm:grid-cols-2 xl:grid-cols-4">

        {metrics.map((metric, index) => (
          <MetricCard
            key={metric.title}
            {...metric}
            value={metric.value ?? '—'}
            index={index}
          />
        ))}

      </div>

      <div className="rounded-2xl border border-border bg-panel p-6">

        <div className="flex flex-wrap items-center justify-between gap-4">

          <div className="flex items-center gap-3">

            <div className="rounded-xl bg-success/10 p-3 text-success">
              <CheckCircle2 size={26} />
            </div>

            <div>
              <h3 className="font-semibold">
                Locator Coverage
              </h3>

              <p className="mt-1 text-xs text-text-secondary">
                Percentage of detected elements
                with valid locators.
              </p>
            </div>

          </div>

          <span className="text-3xl font-bold text-success">
            {coverage.toFixed(1)}%
          </span>

        </div>

        <div
          role="progressbar"
          aria-label="Locator coverage"
          aria-valuemin={0}
          aria-valuemax={100}
          aria-valuenow={coverage}
          className="mt-5 h-3 overflow-hidden rounded-full bg-sidebar"
        >
          <div
            className="h-full rounded-full bg-gradient-to-r from-brand to-success transition-all duration-700"
            style={{ width: `${coverage}%` }}
          />
        </div>

        <p className="mt-3 text-xs text-text-secondary">
          {summary.valid_locators} of{' '}
          {summary.total_elements} detected elements
          have valid locators.
        </p>

      </div>

    </section>
  )
}

export default ScanSummary
