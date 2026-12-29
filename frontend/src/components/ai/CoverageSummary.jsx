
import {
  ChartPie,
  CheckCircle2,
  XCircle,
  AlertTriangle,
  ClipboardList,
  Bot,
  Target,
  ShieldCheck,
} from 'lucide-react'

import {
  PieChart,
  Pie,
  Cell,
  Tooltip,
  ResponsiveContainer,
} from 'recharts'


function DistributionChart({
  title,
  distribution = {},
  colors = [],
}) {

  const data = Object.entries(distribution)
    .map(([name, value]) => ({
      name,
      value: Number(value),
    }))
    .filter(
      (item) =>
        Number.isFinite(item.value) &&
        item.value > 0
    )

  const total = data.reduce(
    (sum, item) => sum + item.value,
    0
  )

  return (

    <div className="rounded-xl border border-border bg-sidebar p-5">

      <h3 className="text-sm font-semibold">
        {title}
      </h3>

      {data.length > 0 ? (

        <>

          <div className="relative mt-4 h-48">

            <ResponsiveContainer
              width="100%"
              height="100%"
            >

              <PieChart>

                <Pie
                  data={data}
                  dataKey="value"
                  nameKey="name"
                  cx="50%"
                  cy="50%"
                  innerRadius={48}
                  outerRadius={75}
                  paddingAngle={3}
                  stroke="none"
                >

                  {data.map((item, index) => (

                    <Cell
                      key={item.name}
                      fill={
                        colors.length > 0
                          ? colors[index % colors.length]
                          : '#9333ea'
                      }
                    />

                  ))}

                </Pie>

                <Tooltip
                  contentStyle={{
                    backgroundColor: '#211e30',
                    border: '1px solid #352f49',
                    borderRadius: '10px',
                    color: '#f8fafc',
                  }}
                  itemStyle={{
                    color: '#f8fafc',
                  }}
                />

              </PieChart>

            </ResponsiveContainer>

            <div className="pointer-events-none absolute inset-0 flex flex-col items-center justify-center">

              <p className="text-2xl font-bold">
                {total}
              </p>

              <p className="text-xs text-text-secondary">
                Total
              </p>

            </div>

          </div>

          <div className="mt-4 space-y-3">

            {data.map((item, index) => (

              <div
                key={item.name}
                className="flex items-center gap-2 text-xs"
              >

                <span
                  className="h-3 w-3 shrink-0 rounded-sm"
                  style={{
                    backgroundColor:
                      colors.length > 0
                        ? colors[index % colors.length]
                        : '#9333ea',
                  }}
                />

                <span className="flex-1 text-text-secondary">

                  {item.name}

                </span>

                <span className="font-medium">

                  {item.value}

                </span>

                <span className="w-14 text-right text-text-secondary">

                  {((item.value / total) * 100).toFixed(1)}%

                </span>

              </div>

            ))}

          </div>

        </>

      ) : (

        <p className="py-12 text-center text-sm text-text-secondary">

          No distribution data available.

        </p>

      )}

    </div>

  )

}


function CoverageSummary({ result }) {

  if (!result) {
    return null
  }

  const summary = result.summary || {}

  const rawPercentage = Number(
    summary.scenario_coverage_percentage
  )

  const percentage =
    Number.isFinite(rawPercentage)
      ? Math.min(100, Math.max(0, rawPercentage))
      : 0

  const coveredScenarios = Array.isArray(
    result.covered_scenarios
  )
    ? result.covered_scenarios
    : []

  const uncoveredScenarios = Array.isArray(
    result.uncovered_scenarios
  )
    ? result.uncovered_scenarios
    : []

  const scenarioRows = [

    ...coveredScenarios.map((scenario) => ({
      ...scenario,
      covered: true,
    })),

    ...uncoveredScenarios.map((scenario) => ({
      ...scenario,
      covered: false,
    })),

  ]

  const metrics = [

    {
      label: 'Total Scenarios',
      value: summary.total_scenarios ?? '—',
      icon: ClipboardList,
      color: 'text-brand-light',
    },

    {
      label: 'Covered Scenarios',
      value: summary.covered_scenarios ?? '—',
      icon: CheckCircle2,
      color: 'text-success',
    },

    {
      label: 'Uncovered Scenarios',
      value: summary.uncovered_scenarios ?? '—',
      icon: XCircle,
      color: 'text-danger',
    },

    {
      label: 'Total Test Cases',
      value: summary.total_test_cases ?? '—',
      icon: Target,
      color: 'text-info',
    },

    {
      label: 'Automation Supported',
      value: summary.automation_supported ?? '—',
      icon: Bot,
      color: 'text-success',
    },

    {
      label: 'Manual Only',
      value: summary.manual_only ?? '—',
      icon: ClipboardList,
      color: 'text-info',
    },

    {
      label: 'Pending Approval',
      value:
        result.approval_distribution?.PENDING ?? 0,
      icon: ShieldCheck,
      color: 'text-warning',
    },

    {
      label: 'Automation Percentage',
      value:
        summary.automation_percentage != null
          ? `${summary.automation_percentage}%`
          : '—',
      icon: Bot,
      color: 'text-brand-light',
    },

  ]

  const typeCoverage = Object.entries(
    result.scenario_type_coverage || {}
  )

  const recommendations = Array.isArray(
    result.recommendations
  )
    ? result.recommendations
    : []

  const circumference = 2 * Math.PI * 65

  const strokeOffset =
    circumference * (1 - percentage / 100)

  return (

    <section className="rounded-2xl border border-border bg-panel p-6">

      {/* Header */}

      <div className="flex items-center gap-3">

        <div className="rounded-xl bg-brand/15 p-3 text-brand-light">

          <ChartPie size={24} />

        </div>

        <div>

          <h2 className="text-xl font-semibold">
            Test Coverage Analysis
          </h2>

          <p className="mt-1 text-xs text-text-secondary">

            Scenario coverage, testing techniques
            and automation readiness.

          </p>

        </div>

      </div>

      {/* Report metadata */}

      <div className="mt-5 space-y-3 rounded-xl border border-border bg-sidebar p-4">

        {[
          ['Coverage ID', result.coverage_id],
          ['Application', result.application_name],
          [
            'Scenario Generation',
            result.source_scenario_generation_id,
          ],
          [
            'Test Case Generation',
            result.source_test_case_generation_id,
          ],
        ].map(([label, value]) => (

          <div key={label}>

            <p className="text-xs text-text-secondary">
              {label}
            </p>

            <p className="mt-1 break-all text-xs text-brand-light">
              {value || '—'}
            </p>

          </div>

        ))}

      </div>

      {/* Main coverage indicator */}

      <div className="mt-6 flex flex-wrap items-center justify-center gap-8 rounded-xl border border-border bg-sidebar p-6">

        <div className="relative h-44 w-44 shrink-0">

          <svg
            viewBox="0 0 160 160"
            className="h-full w-full"
            role="img"
            aria-label={`${percentage}% scenario coverage`}
          >

            <circle
              cx="80"
              cy="80"
              r="65"
              fill="none"
              stroke="#352f49"
              strokeWidth="12"
            />

            <circle
              cx="80"
              cy="80"
              r="65"
              fill="none"
              stroke={
                percentage === 100
                  ? '#22c55e'
                  : '#9333ea'
              }
              strokeWidth="12"
              strokeLinecap="round"
              strokeDasharray={circumference}
              strokeDashoffset={strokeOffset}
              transform="rotate(-90 80 80)"
            />

          </svg>

          <div className="absolute inset-0 flex flex-col items-center justify-center">

            <p className="text-3xl font-bold">

              {percentage.toFixed(1)}%

            </p>

            <p className="mt-1 text-xs text-text-secondary">

              Scenario Coverage

            </p>

          </div>

        </div>

        <div className="min-w-48 flex-1">

          <h3 className="text-lg font-semibold">

            {percentage === 100 &&
            Number(summary.total_scenarios) > 0
              ? 'All Generated Scenarios Covered'
              : 'Scenario Coverage Overview'}

          </h3>

          <p className="mt-3 text-sm leading-relaxed text-text-secondary">

            {summary.covered_scenarios ?? 0} of{' '}
            {summary.total_scenarios ?? 0} generated
            scenarios have associated test cases.

          </p>

          <p className="mt-3 text-xs text-text-secondary">

            Coverage measures scenario mapping,
            not test execution success.

          </p>

        </div>

      </div>

      {/* Summary metrics */}

      <div className="mt-6 grid grid-cols-2 gap-4 xl:grid-cols-4">

        {metrics.map((metric) => {

          const Icon = metric.icon

          return (

            <div
              key={metric.label}
              className="rounded-xl border border-border bg-sidebar p-4"
            >

              <div className="flex items-center justify-between gap-2">

                <p className="text-xs text-text-secondary">
                  {metric.label}
                </p>

                <Icon
                  size={19}
                  className={metric.color}
                />

              </div>

              <p className={`mt-3 text-2xl font-bold ${metric.color}`}>

                {metric.value}

              </p>

            </div>

          )

        })}

      </div>

      {/* Distribution charts */}

      <div className="mt-6 grid gap-4 lg:grid-cols-2">

        <DistributionChart
          title="Test Case Distribution"
          distribution={{
            Positive: summary.positive_test_cases ?? 0,
            Negative: summary.negative_test_cases ?? 0,
          }}
          colors={[
            '#22c55e',
            '#ef4444',
          ]}
        />

        <DistributionChart
          title="Testing Technique Distribution"
          distribution={result.technique_distribution}
          colors={[
            '#38bdf8',
            '#9333ea',
            '#f59e0b',
            '#22c55e',
          ]}
        />

        <DistributionChart
          title="Priority Distribution"
          distribution={result.priority_distribution}
          colors={[
            '#f97316',
            '#f59e0b',
            '#38bdf8',
          ]}
        />

        <DistributionChart
          title="Approval Status Distribution"
          distribution={result.approval_distribution}
          colors={[
            '#f59e0b',
            '#22c55e',
            '#ef4444',
          ]}
        />

      </div>

      {/* Coverage by scenario type */}

      <div className="mt-6 rounded-xl border border-border bg-sidebar p-5">

        <h3 className="mb-5 text-sm font-semibold">

          Coverage by Scenario Type

        </h3>

        <div className="space-y-5">

          {typeCoverage.map(([name, data]) => {

            const value = Number(
              data.coverage_percentage
            )

            const coverage =
              Number.isFinite(value)
                ? Math.max(0, Math.min(100, value))
                : 0

            return (

              <div key={name}>

                <div className="mb-2 flex items-center justify-between gap-3 text-xs">

                  <span className="font-medium">

                    {name}

                  </span>

                  <span className="text-text-secondary">

                    {data.covered_scenarios} /{' '}
                    {data.total_scenarios} — {coverage}%

                  </span>

                </div>

                <div className="h-2.5 overflow-hidden rounded-full bg-panel">

                  <div
                    className="h-full rounded-full bg-brand transition-all"
                    style={{
                      width: `${coverage}%`,
                    }}
                  />

                </div>

              </div>

            )

          })}

          {typeCoverage.length === 0 && (

            <p className="text-xs text-text-secondary">

              No scenario type coverage available.

            </p>

          )}

        </div>

      </div>

      {/* Scenario coverage table */}

      <div className="mt-6">

        <h3 className="mb-4 text-sm font-semibold">

          Scenario Coverage Details

        </h3>

        <div className="overflow-x-auto rounded-xl border border-border">

          <table className="w-full min-w-[750px] text-left text-sm">

            <thead className="bg-sidebar text-xs text-text-secondary">

              <tr>

                {[
                  'Scenario ID',
                  'Scenario Title',
                  'Type',
                  'Priority',
                  'Coverage Status',
                ].map((heading) => (

                  <th
                    key={heading}
                    scope="col"
                    className="px-4 py-4 font-medium"
                  >

                    {heading}

                  </th>

                ))}

              </tr>

            </thead>

            <tbody className="divide-y divide-border">

              {scenarioRows.map((scenario) => (

                <tr
                  key={scenario.scenario_id}
                  className="hover:bg-panel-hover"
                >

                  <td className="px-4 py-4 font-mono text-xs text-brand-light">

                    {scenario.scenario_id}

                  </td>

                  <td className="min-w-56 px-4 py-4 text-sm">

                    {scenario.title}

                  </td>

                  <td className="px-4 py-4 text-xs">

                    {scenario.type || '—'}

                  </td>

                  <td className="px-4 py-4 text-xs">

                    {scenario.priority || '—'}

                  </td>

                  <td className="px-4 py-4">

                    {scenario.covered ? (

                      <span className="flex items-center gap-2 text-xs text-success">

                        <CheckCircle2 size={17} />

                        Covered

                      </span>

                    ) : (

                      <span className="flex items-center gap-2 text-xs text-danger">

                        <XCircle size={17} />

                        Uncovered

                      </span>

                    )}

                  </td>

                </tr>

              ))}

              {scenarioRows.length === 0 && (

                <tr>

                  <td
                    colSpan={5}
                    className="p-10 text-center text-sm text-text-secondary"
                  >

                    No scenario coverage details available.

                  </td>

                </tr>

              )}

            </tbody>

          </table>

        </div>

      </div>

      {/* Recommendations */}

      <div className="mt-6 rounded-xl border border-warning/20 bg-warning/5 p-5">

        <div className="flex items-center gap-2">

          <AlertTriangle
            size={22}
            className="text-warning"
          />

          <h3 className="text-sm font-semibold text-warning">

            Coverage Recommendations

          </h3>

        </div>

        {recommendations.length > 0 ? (

          <ul className="mt-4 list-disc space-y-2 pl-5 text-sm leading-relaxed text-text-secondary">

            {recommendations.map((item, index) => (

              <li key={index}>

                {item}

              </li>

            ))}

          </ul>

        ) : (

          <p className="mt-3 text-xs text-text-secondary">

            No additional recommendations returned.

          </p>

        )}

      </div>

      {/* Coverage report location */}

      {result.report_file && (

        <div className="mt-5 rounded-xl border border-border bg-sidebar p-4">

          <p className="text-xs text-text-secondary">

            Generated Report Location

          </p>

          <p className="mt-2 break-all font-mono text-xs text-brand-light">

            {result.report_file}

          </p>

        </div>

      )}

    </section>

  )

}

export default CoverageSummary
