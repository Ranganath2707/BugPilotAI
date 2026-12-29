
import { useState } from 'react'

import {
  ListChecks,
  Search,
  Eye,
  CheckCircle2,
  XCircle,
  Filter,
  ClipboardList,
} from 'lucide-react'

function ScenarioTable({
  scenarios = [],
  onInspect,
}) {

  const [search, setSearch] = useState('')
  const [type, setType] = useState('ALL')
  const [priority, setPriority] = useState('ALL')

  const positiveCount = scenarios.filter(
    (scenario) => scenario.type === 'Positive'
  ).length

  const negativeCount = scenarios.filter(
    (scenario) => scenario.type === 'Negative'
  ).length

  const priorities = [
    ...new Set(
      scenarios
        .map((scenario) => scenario.priority)
        .filter(Boolean)
    ),
  ]

  const filteredScenarios = scenarios.filter(
    (scenario) => {

      const searchText = [
        scenario.scenario_id,
        scenario.title,
        scenario.description,
        scenario.type,
        scenario.technique,
        scenario.priority,
        scenario.expected_behavior,
      ]
        .filter(Boolean)
        .join(' ')
        .toLowerCase()

      const matchesSearch =
        searchText.includes(
          search.trim().toLowerCase()
        )

      const matchesType =
        type === 'ALL' ||
        scenario.type === type

      const matchesPriority =
        priority === 'ALL' ||
        scenario.priority === priority

      return (
        matchesSearch &&
        matchesType &&
        matchesPriority
      )

    }
  )

  function clearFilters() {

    setSearch('')
    setType('ALL')
    setPriority('ALL')

  }

  const metrics = [

    {
      label: 'Total Scenarios',
      value: scenarios.length,
      icon: ClipboardList,
      color: 'text-brand-light',
    },

    {
      label: 'Positive Scenarios',
      value: positiveCount,
      icon: CheckCircle2,
      color: 'text-success',
    },

    {
      label: 'Negative Scenarios',
      value: negativeCount,
      icon: XCircle,
      color: 'text-danger',
    },

  ]

  const inputClass =
    'rounded-xl border border-border ' +
    'bg-sidebar px-4 py-3 text-sm ' +
    'outline-none focus:border-brand'

  return (

    <section className="rounded-2xl border border-border bg-panel p-6">

      <div className="flex items-center gap-3">

        <div className="rounded-xl bg-brand/15 p-3 text-brand-light">

          <ListChecks size={24} />

        </div>

        <div>

          <h2 className="text-xl font-semibold">
            AI Generated Scenarios
          </h2>

          <p className="mt-1 text-xs text-text-secondary">
            Search, filter and inspect generated scenarios.
          </p>

        </div>

      </div>

      {/* Summary cards */}

      <div className="mt-6 grid gap-4 sm:grid-cols-3">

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
                  size={20}
                  className={metric.color}
                />

              </div>

              <p className={`mt-3 text-3xl font-bold ${metric.color}`}>

                {metric.value}

              </p>

            </div>

          )

        })}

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
            aria-label="Search scenarios"
            placeholder="Search scenarios..."
            value={search}
            onChange={(event) =>
              setSearch(event.target.value)
            }
            className={`${inputClass} w-full pl-10`}
          />

        </div>

        <select
          aria-label="Filter scenario type"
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
          aria-label="Filter scenario priority"
          value={priority}
          onChange={(event) =>
            setPriority(event.target.value)
          }
          className={inputClass}
        >

          <option value="ALL">
            All Priorities
          </option>

          {priorities.map((item) => (

            <option
              key={item}
              value={item}
            >
              {item}
            </option>

          ))}

        </select>

        <button
          type="button"
          onClick={clearFilters}
          className="flex items-center gap-2 rounded-xl border border-border px-4 py-3 text-xs text-text-secondary hover:bg-panel-hover"
        >

          <Filter size={16} />

          Clear Filters

        </button>

      </div>

      <p className="my-4 text-xs text-text-secondary">

        Showing {filteredScenarios.length} of{' '}
        {scenarios.length} scenarios

      </p>

      {/* Scenario table */}

      <div className="overflow-x-auto rounded-xl border border-border">

        <table className="w-full min-w-[900px] text-left text-sm">

          <thead className="bg-sidebar text-xs text-text-secondary">

            <tr>

              {[
                'Scenario ID',
                'Scenario Title',
                'Type',
                'Technique',
                'Priority',
                'Review Status',
                'Action',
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

            {filteredScenarios.map((scenario) => (

              <tr
                key={scenario.scenario_id}
                className="transition-colors hover:bg-panel-hover"
              >

                <td className="whitespace-nowrap px-4 py-4 font-mono text-xs text-brand-light">

                  {scenario.scenario_id}

                </td>

                <td className="min-w-60 px-4 py-4 font-medium">

                  {scenario.title}

                </td>

                <td className="px-4 py-4">

                  <span className={`rounded-lg px-2.5 py-1 text-xs ${
                    scenario.type === 'Positive'
                      ? 'bg-success/10 text-success'
                      : scenario.type === 'Negative'
                        ? 'bg-danger/10 text-danger'
                        : 'bg-sidebar text-text-secondary'
                  }`}>

                    {scenario.type || 'Unknown'}

                  </span>

                </td>

                <td className="px-4 py-4 text-xs">

                  {scenario.technique || '—'}

                </td>

                <td className="px-4 py-4">

                  <span className={`text-xs font-medium ${
                    scenario.priority === 'High'
                      ? 'text-danger'
                      : scenario.priority === 'Medium'
                        ? 'text-warning'
                        : 'text-text-secondary'
                  }`}>

                    {scenario.priority || '—'}

                  </span>

                </td>

                <td className="px-4 py-4">

                  <span className="text-xs text-text-secondary">

                    {scenario.approval_status ||
                      'Not specified'}

                  </span>

                </td>

                <td className="px-4 py-4">

                  <button
                    type="button"
                    onClick={() =>
                      onInspect(scenario)
                    }
                    aria-label={`Inspect ${scenario.scenario_id}`}
                    className="flex items-center gap-2 rounded-lg border border-brand/20 bg-brand/10 px-3 py-2 text-xs text-brand-light hover:bg-brand/20"
                  >

                    <Eye size={16} />

                    Inspect

                  </button>

                </td>

              </tr>

            ))}

            {filteredScenarios.length === 0 && (

              <tr>

                <td
                  colSpan={7}
                  className="px-4 py-12 text-center text-sm text-text-secondary"
                >

                  {scenarios.length === 0
                    ? 'No scenarios generated yet.'
                    : 'No scenarios match your filters.'}

                </td>

              </tr>

            )}

          </tbody>

        </table>

      </div>

    </section>

  )

}

export default ScenarioTable
