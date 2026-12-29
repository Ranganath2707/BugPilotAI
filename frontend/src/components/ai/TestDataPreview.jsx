
import { useState } from 'react'

import {
  Database,
  Search,
  Copy,
  CheckCircle2,
  XCircle,
  AlertTriangle,
  Layers,
} from 'lucide-react'

import { toast } from 'sonner'

function TestDataPreview({
  result,
  elements = [],
}) {

  const [search, setSearch] = useState('')
  const [technique, setTechnique] = useState('ALL')
  const [validity, setValidity] = useState('ALL')

  if (!result) {
    return null
  }

  const summary = result.summary || {}

  const fields = Array.isArray(result.fields)
    ? result.fields
    : []

  const rows = fields.flatMap((field) => {

    const element = elements.find(
      (item) =>
        item.element_id === field.element_id
    )

    const fieldName =
      element?.label ||
      element?.name ||
      field.locator ||
      field.element_id

    return (field.test_data || []).map(
      (candidate, index) => ({

        ...candidate,

        rowId: `${field.element_id}-${index}`,

        elementId: field.element_id,

        fieldName,

        locator: field.locator,

        fieldType: field.field_type,

      })
    )

  })

  const filteredRows = rows.filter((row) => {

    const searchText = [
      row.fieldName,
      row.locator,
      row.value,
      row.description,
      row.technique,
    ]
      .join(' ')
      .toLowerCase()

    const matchesSearch =
      searchText.includes(
        search.trim().toLowerCase()
      )

    const matchesTechnique =
      technique === 'ALL' ||
      row.technique === technique

    const matchesValidity =
      validity === 'ALL' ||
      (
        validity === 'VALID' &&
        row.expected_valid === true
      ) ||
      (
        validity === 'INVALID' &&
        row.expected_valid === false
      )

    return (
      matchesSearch &&
      matchesTechnique &&
      matchesValidity
    )

  })

  const metrics = [

    {
      label: 'Total Candidates',
      value: summary.total_test_data ?? rows.length,
      color: 'text-brand-light',
    },

    {
      label: 'Fields Covered',
      value: summary.total_fields ?? fields.length,
      color: 'text-info',
    },

    {
      label: 'BVA Candidates',
      value: summary.boundary_value_cases ?? '—',
      color: 'text-success',
    },

    {
      label: 'EP Candidates',
      value:
        summary.equivalence_partition_cases ?? '—',
      color: 'text-warning',
    },

  ]

  async function copyValue(value) {

    try {

      await navigator.clipboard.writeText(
        String(value ?? '')
      )

      toast.success('Test data copied.')

    } catch {

      toast.error('Unable to copy test data.')

    }

  }

  function clearFilters() {

    setSearch('')
    setTechnique('ALL')
    setValidity('ALL')

  }

  const inputClass =
    'rounded-xl border border-border bg-sidebar ' +
    'px-4 py-3 text-sm outline-none focus:border-brand'

  return (

    <section className="rounded-2xl border border-border bg-panel p-6">

      {/* Header */}

      <div className="flex items-center gap-3">

        <div className="rounded-xl bg-brand/15 p-3 text-brand-light">

          <Database size={24} />

        </div>

        <div>

          <h2 className="text-xl font-semibold">
            Intelligent Test Data
          </h2>

          <p className="mt-1 text-xs text-text-secondary">
            Boundary Value Analysis and Equivalence Partitioning
          </p>

        </div>

      </div>

      {/* Generation metadata */}

      <div className="mt-5 rounded-xl border border-border bg-sidebar p-4">

        <p className="text-xs text-text-secondary">
          Generation ID
        </p>

        <p className="mt-2 break-all font-mono text-xs text-brand-light">
          {result.generation_id}
        </p>

        <p className="mt-3 text-xs text-text-secondary">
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

      {/* Field-level validation rules */}

      <div className="mt-6">

        <h3 className="mb-4 flex items-center gap-2 text-sm font-semibold">

          <Layers
            size={18}
            className="text-brand-light"
          />

          Field Validation Rules

        </h3>

        <div className="space-y-3">

          {fields.map((field) => {

            const rules = Object.entries(
              field.validation_rules || {}
            )

            return (

              <details
                key={field.element_id}
                className="rounded-xl border border-border bg-sidebar p-4"
              >

                <summary className="cursor-pointer text-sm font-medium">

                  <span className="text-brand-light">
                    {field.locator}
                  </span>

                  {' — '}

                  {field.field_type}

                  {' — '}

                  {field.test_data?.length || 0}
                  {' candidates'}

                </summary>

                <div className="mt-4 grid gap-3 sm:grid-cols-2">

                  {rules.map(([name, value]) => (

                    <div
                      key={name}
                      className="rounded-lg border border-border bg-panel p-3"
                    >

                      <p className="text-xs capitalize text-text-secondary">

                        {name.replaceAll('_', ' ')}

                      </p>

                      <p className="mt-2 break-all text-sm">

                        {typeof value === 'object'
                          ? JSON.stringify(value)
                          : String(value)}

                      </p>

                    </div>

                  ))}

                </div>

              </details>

            )

          })}

        </div>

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
            aria-label="Search test data"
            placeholder="Search field, value or description..."
            value={search}
            onChange={(event) =>
              setSearch(event.target.value)
            }
            className={`${inputClass} w-full pl-10`}
          />

        </div>

        <select
          aria-label="Filter testing technique"
          value={technique}
          onChange={(event) =>
            setTechnique(event.target.value)
          }
          className={inputClass}
        >

          <option value="ALL">
            All Techniques
          </option>

          <option value="Boundary Value Analysis">
            Boundary Value Analysis
          </option>

          <option value="Equivalence Partitioning">
            Equivalence Partitioning
          </option>

        </select>

        <select
          aria-label="Filter expected validity"
          value={validity}
          onChange={(event) =>
            setValidity(event.target.value)
          }
          className={inputClass}
        >

          <option value="ALL">
            All Values
          </option>

          <option value="VALID">
            Expected Valid
          </option>

          <option value="INVALID">
            Expected Invalid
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

        Showing {filteredRows.length} of {rows.length} candidates

      </p>

      {/* Test data table */}

      <div className="overflow-x-auto rounded-xl border border-border">

        <table className="w-full min-w-[950px] text-left text-sm">

          <thead className="bg-sidebar text-xs text-text-secondary">

            <tr>

              {[
                'Field',
                'Test Value',
                'Technique',
                'Expected Validity',
                'Description',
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

            {filteredRows.map((row) => (

              <tr
                key={row.rowId}
                className="hover:bg-panel-hover"
              >

                <td className="px-4 py-4">

                  <p className="font-medium">
                    {row.fieldName}
                  </p>

                  <p className="mt-1 font-mono text-xs text-brand-light">
                    {row.locator}
                  </p>

                </td>

                <td className="max-w-56 px-4 py-4">

                  <code className="break-all whitespace-pre-wrap rounded bg-sidebar px-2 py-1 text-xs">

                    {row.value === ''
                      ? '(Empty string)'
                      : String(row.value ?? '—')}

                  </code>

                  {row.input_length != null && (

                    <p className="mt-2 text-xs text-text-secondary">

                      Length: {row.input_length}

                    </p>

                  )}

                </td>

                <td className="px-4 py-4 text-xs">

                  {row.technique}

                </td>

                <td className="px-4 py-4">

                  {row.expected_valid === true ? (

                    <span className="flex items-center gap-2 text-xs text-success">

                      <CheckCircle2 size={16} />

                      Valid

                    </span>

                  ) : row.expected_valid === false ? (

                    <span className="flex items-center gap-2 text-xs text-danger">

                      <XCircle size={16} />

                      Invalid

                    </span>

                  ) : (

                    <span className="text-xs text-text-secondary">

                      Unknown

                    </span>

                  )}

                </td>

                <td className="min-w-56 px-4 py-4">

                  <p className="text-xs leading-relaxed">

                    {row.description}

                  </p>

                  {row.review_note && (

                    <div className="mt-3 flex items-start gap-2 rounded-lg bg-warning/10 p-3 text-xs text-warning">

                      <AlertTriangle
                        size={16}
                        className="shrink-0"
                      />

                      {row.review_note}

                    </div>

                  )}

                </td>

                <td className="px-4 py-4">

                  <button
                    type="button"
                    onClick={() =>
                      copyValue(row.value)
                    }
                    aria-label={`Copy value for ${row.fieldName}`}
                    className="rounded-lg border border-border p-2 text-brand-light hover:bg-brand/10"
                  >

                    <Copy size={17} />

                  </button>

                </td>

              </tr>

            ))}

            {filteredRows.length === 0 && (

              <tr>

                <td
                  colSpan={6}
                  className="px-4 py-12 text-center text-sm text-text-secondary"
                >

                  No matching test data candidates.

                </td>

              </tr>

            )}

          </tbody>

        </table>

      </div>

      {/* Review warning */}

      <div className="mt-5 flex items-start gap-3 rounded-xl border border-warning/20 bg-warning/5 p-4">

        <AlertTriangle
          size={22}
          className="shrink-0 text-warning"
        />

        <p className="text-xs leading-relaxed text-text-secondary">

          Generated values represent expected input
          validity, not actual execution results.
          Review browser behaviour and application
          requirements before using these candidates
          in automated test cases.

        </p>

      </div>

    </section>

  )

}

export default TestDataPreview
