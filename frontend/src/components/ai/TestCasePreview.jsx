
import { useState } from 'react'

import {
  ClipboardCheck,
  Search,
  Bot,
  UserRound,
  ShieldAlert,
  ChevronDown,
  ListChecks,
  Code2,
  Target,
  Database,
} from 'lucide-react'

function TestCasePreview({ result }) {

  const [search, setSearch] = useState('')
  const [type, setType] = useState('ALL')
  const [mode, setMode] = useState('ALL')

  if (!result) {
    return null
  }

  const testCases = Array.isArray(result.test_cases)
    ? result.test_cases
    : []

  const automationCount = testCases.filter(
    (item) => item.automation_supported === true
  ).length

  const manualCount = testCases.filter(
    (item) => item.automation_supported === false
  ).length

  const pendingCount = testCases.filter(
    (item) => item.approval_status === 'PENDING'
  ).length

  const filteredCases = testCases.filter((item) => {

    const searchText = [
      item.test_case_id,
      item.scenario_id,
      item.scenario,
      item.type,
      item.priority,
      item.technique,
      item.expected_result,
    ]
      .filter(Boolean)
      .join(' ')
      .toLowerCase()

    const matchesSearch = searchText.includes(
      search.trim().toLowerCase()
    )

    const matchesType =
      type === 'ALL' || item.type === type

    const matchesMode =
      mode === 'ALL' ||
      (
        mode === 'AUTOMATION' &&
        item.automation_supported === true
      ) ||
      (
        mode === 'MANUAL' &&
        item.automation_supported === false
      )

    return (
      matchesSearch &&
      matchesType &&
      matchesMode
    )

  })

  const metrics = [

    {
      label: 'Total Test Cases',
      value: testCases.length,
      color: 'text-brand-light',
    },

    {
      label: 'Automation Supported',
      value: automationCount,
      color: 'text-success',
    },

    {
      label: 'Manual Only',
      value: manualCount,
      color: 'text-info',
    },

    {
      label: 'Pending Review',
      value: pendingCount,
      color: 'text-warning',
    },

  ]

  const inputClass =
    'rounded-xl border border-border bg-sidebar ' +
    'px-4 py-3 text-sm outline-none focus:border-brand'

  function formatValue(value) {

    if (value === '') {
      return '(Empty string)'
    }

    if (value == null) {
      return '—'
    }

    return typeof value === 'object'
      ? JSON.stringify(value)
      : String(value)

  }

  function clearFilters() {

    setSearch('')
    setType('ALL')
    setMode('ALL')

  }

  return (

    <section className="rounded-2xl border border-border bg-panel p-6">

      {/* Header */}

      <div className="flex items-center gap-3">

        <div className="rounded-xl bg-brand/15 p-3 text-brand-light">

          <ClipboardCheck size={24} />

        </div>

        <div>

          <h2 className="text-xl font-semibold">
            Generated Test Cases
          </h2>

          <p className="mt-1 text-xs text-text-secondary">
            Inspect manual and automation test instructions.
          </p>

        </div>

      </div>

      {/* Generation metadata */}

      <div className="mt-5 space-y-3 rounded-xl border border-border bg-sidebar p-4">

        <div>

          <p className="text-xs text-text-secondary">
            Test Case Generation ID
          </p>

          <p className="mt-1 break-all font-mono text-xs text-brand-light">
            {result.generation_id}
          </p>

        </div>

        <div>

          <p className="text-xs text-text-secondary">
            Source Scenario Generation
          </p>

          <p className="mt-1 break-all font-mono text-xs">
            {result.source_scenario_generation_id || '—'}
          </p>

        </div>

        <p className="text-xs text-text-secondary">

          Review Status: {result.review_status || 'Not specified'}

        </p>

      </div>

      {/* Summary metrics */}

      <div className="mt-6 grid grid-cols-2 gap-4 xl:grid-cols-4">

        {metrics.map((metric) => (

          <div
            key={metric.label}
            className="rounded-xl border border-border bg-sidebar p-4"
          >

            <p className="text-xs text-text-secondary">
              {metric.label}
            </p>

            <p className={`mt-3 text-3xl font-bold ${metric.color}`}>
              {metric.value}
            </p>

          </div>

        ))}

      </div>

      {/* Search and filters */}

      <div className="mt-6 flex flex-wrap gap-3">

        <div className="relative min-w-48 flex-1">

          <Search
            size={18}
            className="absolute left-3 top-3.5 text-text-secondary"
          />

          <input
            type="search"
            aria-label="Search test cases"
            value={search}
            onChange={(event) =>
              setSearch(event.target.value)
            }
            placeholder="Search test cases..."
            className={`${inputClass} w-full pl-10`}
          />

        </div>

        <select
          aria-label="Filter test case type"
          value={type}
          onChange={(event) =>
            setType(event.target.value)
          }
          className={inputClass}
        >

          <option value="ALL">All Types</option>
          <option value="Positive">Positive</option>
          <option value="Negative">Negative</option>

        </select>

        <select
          aria-label="Filter execution mode"
          value={mode}
          onChange={(event) =>
            setMode(event.target.value)
          }
          className={inputClass}
        >

          <option value="ALL">All Modes</option>

          <option value="AUTOMATION">
            Automation Supported
          </option>

          <option value="MANUAL">
            Manual Only
          </option>

        </select>

        <button
          type="button"
          onClick={clearFilters}
          className="rounded-xl border border-border px-4 py-3 text-xs text-text-secondary hover:bg-panel-hover"
        >

          Clear Filters

        </button>

      </div>

      <p className="my-4 text-xs text-text-secondary">

        Showing {filteredCases.length} of {testCases.length} test cases

      </p>

      {/* Test case cards */}

      <div className="space-y-4">

        {filteredCases.map((item) => (

          <details
            key={item.test_case_id}
            className="group rounded-xl border border-border bg-sidebar"
          >

            <summary className="flex cursor-pointer list-none items-start gap-3 p-5">

              <div className="min-w-0 flex-1">

                <p className="font-mono text-xs text-brand-light">
                  {item.test_case_id}
                </p>

                <h3 className="mt-2 text-sm font-semibold leading-relaxed">

                  {item.scenario || 'Untitled test case'}

                </h3>

                <div className="mt-3 flex flex-wrap gap-3 text-xs">

                  <span className={
                    item.type === 'Positive'
                      ? 'text-success'
                      : item.type === 'Negative'
                        ? 'text-danger'
                        : 'text-text-secondary'
                  }>

                    {item.type || 'Unknown type'}

                  </span>

                  <span className="text-text-secondary">

                    {item.technique || '—'}

                  </span>

                  <span className="text-warning">

                    {item.priority || 'Unknown'} Priority

                  </span>

                </div>

                <div className="mt-3 flex flex-wrap gap-3 text-xs">

                  {item.automation_supported === true ? (

                    <span className="flex items-center gap-2 text-success">

                      <Bot size={16} />

                      Automation Supported

                    </span>

                  ) : item.automation_supported === false ? (

                    <span className="flex items-center gap-2 text-info">

                      <UserRound size={16} />

                      Manual Only

                    </span>

                  ) : (

                    <span className="text-text-secondary">

                      Automation status unknown

                    </span>

                  )}

                  <span className="text-warning">

                    {item.approval_status || 'Review status unspecified'}

                  </span>

                </div>

              </div>

              <ChevronDown
                size={20}
                className="shrink-0 text-text-secondary transition-transform group-open:rotate-180"
              />

            </summary>

            <div className="space-y-6 border-t border-border p-5">

              {/* Scenario reference */}

              <div className="rounded-lg border border-border bg-panel p-3">

                <p className="text-xs text-text-secondary">
                  Source Scenario ID
                </p>

                <p className="mt-2 font-mono text-xs text-brand-light">
                  {item.scenario_id || '—'}
                </p>

              </div>

              {/* Preconditions */}

              <div>

                <h4 className="mb-3 text-sm font-semibold">

                  Preconditions

                </h4>

                {Array.isArray(item.preconditions) &&
                  item.preconditions.length > 0 ? (

                    <ul className="list-disc space-y-2 pl-5 text-sm text-text-secondary">

                      {item.preconditions.map(
                        (condition, index) => (

                          <li key={index}>
                            {condition}
                          </li>

                        )
                      )}

                    </ul>

                  ) : (

                    <p className="text-xs text-text-secondary">
                      No preconditions specified.
                    </p>

                  )}

              </div>

              {/* Test data */}

              <div>

                <h4 className="mb-3 flex items-center gap-2 text-sm font-semibold">

                  <Database
                    size={18}
                    className="text-brand-light"
                  />

                  Test Data

                </h4>

                <div className="overflow-x-auto rounded-xl border border-border">

                  <table className="w-full text-left text-sm">

                    <thead className="bg-panel text-xs text-text-secondary">

                      <tr>
                        <th className="px-4 py-3">Field</th>
                        <th className="px-4 py-3">Value</th>
                      </tr>

                    </thead>

                    <tbody className="divide-y divide-border">

                      {Object.entries(
                        item.test_data || {}
                      ).map(([name, value]) => (

                        <tr key={name}>

                          <td className="px-4 py-3 text-xs">
                            {name}
                          </td>

                          <td className="break-all px-4 py-3 font-mono text-xs">

                            {formatValue(value)}

                          </td>

                        </tr>

                      ))}

                      {Object.keys(
                        item.test_data || {}
                      ).length === 0 && (

                        <tr>

                          <td
                            colSpan={2}
                            className="p-4 text-xs text-text-secondary"
                          >

                            No test data specified.

                          </td>

                        </tr>

                      )}

                    </tbody>

                  </table>

                </div>

              </div>

              {/* Manual testing steps */}

              <div>

                <h4 className="mb-3 flex items-center gap-2 text-sm font-semibold">

                  <ListChecks
                    size={18}
                    className="text-brand-light"
                  />

                  Manual Testing Steps

                </h4>

                <ol className="space-y-3">

                  {(item.manual_steps || []).map(
                    (step, index) => (

                      <li
                        key={index}
                        className="flex items-start gap-3 rounded-lg border border-border bg-panel p-3"
                      >

                        <span className="flex h-7 w-7 shrink-0 items-center justify-center rounded-lg bg-brand/15 text-xs font-semibold text-brand-light">

                          {index + 1}

                        </span>

                        <p className="pt-1 text-sm leading-relaxed">

                          {formatValue(step)}

                        </p>

                      </li>

                    )
                  )}

                </ol>

                {!item.manual_steps?.length && (

                  <p className="text-xs text-text-secondary">
                    No manual steps specified.
                  </p>

                )}

              </div>

              {/* Automation steps */}

              <div>

                <h4 className="mb-3 flex items-center gap-2 text-sm font-semibold">

                  <Code2
                    size={18}
                    className="text-brand-light"
                  />

                  Automation Steps

                </h4>

                {item.steps?.length > 0 ? (

                  <div className="overflow-x-auto rounded-xl border border-border">

                    <table className="w-full min-w-[550px] text-left text-xs">

                      <thead className="bg-panel text-text-secondary">

                        <tr>

                          {[
                            'Step',
                            'Action',
                            'Locator',
                            'Value',
                          ].map((heading) => (

                            <th
                              key={heading}
                              className="px-4 py-3 font-medium"
                            >

                              {heading}

                            </th>

                          ))}

                        </tr>

                      </thead>

                      <tbody className="divide-y divide-border">

                        {item.steps.map((step, index) => (

                          <tr key={index}>

                            <td className="px-4 py-3">

                              {index + 1}

                            </td>

                            <td className="px-4 py-3 font-mono text-brand-light">

                              {step.action || '—'}

                            </td>

                            <td className="break-all px-4 py-3 font-mono">

                              {formatValue(step.selector)}

                            </td>

                            <td className="max-w-64 break-all px-4 py-3 font-mono">

                              {formatValue(step.value)}

                            </td>

                          </tr>

                        ))}

                      </tbody>

                    </table>

                  </div>

                ) : (

                  <div className="rounded-xl border border-border bg-panel p-4 text-xs text-text-secondary">

                    No executable automation steps provided.

                  </div>

                )}

              </div>

              {/* Expected result */}

              <div>

                <h4 className="mb-3 flex items-center gap-2 text-sm font-semibold">

                  <Target
                    size={18}
                    className="text-brand-light"
                  />

                  Expected Result

                </h4>

                <div className="whitespace-pre-wrap rounded-xl border border-brand/20 bg-brand/5 p-4 text-sm leading-relaxed">

                  {item.expected_result ||
                    'Expected result not specified.'}

                </div>

              </div>

            </div>

          </details>

        ))}

        {filteredCases.length === 0 && (

          <div className="rounded-xl border border-border bg-sidebar p-10 text-center text-sm text-text-secondary">

            No matching test cases found.

          </div>

        )}

      </div>

      {/* Human review warning */}

      <div className="mt-6 flex items-start gap-3 rounded-xl border border-warning/20 bg-warning/5 p-4">

        <ShieldAlert
          size={24}
          className="shrink-0 text-warning"
        />

        <div>

          <p className="text-sm font-semibold text-warning">

            Human Review Required

          </p>

          <p className="mt-2 text-xs leading-relaxed text-text-secondary">

            AI-generated test cases are proposed testing
            instructions, not verified execution results.
            Review the test data, locators, assertions
            and expected behaviour before approving
            them for automated execution.

          </p>

        </div>

      </div>

    </section>

  )

}

export default TestCasePreview
