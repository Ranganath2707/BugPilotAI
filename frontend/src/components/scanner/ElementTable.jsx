
import { useState } from 'react'

import {
  Search,
  Table2,
  Copy,
  Eye,
  CheckCircle2,
  XCircle,
} from 'lucide-react'

import { toast } from 'sonner'

function ElementTable({
  elements = [],
  onInspect,
}) {
  const [search, setSearch] = useState('')
  const [category, setCategory] = useState('ALL')
  const [validity, setValidity] = useState('ALL')

  const categories = [
    ...new Set(
      elements.map((element) => element.category)
        .filter(Boolean)
    ),
  ]

  const filteredElements = elements.filter(
    (element) => {
      const query = search.trim().toLowerCase()

      const matchesSearch = [
        element.element_id,
        element.label,
        element.text,
        element.id,
        element.name,
        element.type,
        element.primary_locator,
      ].some((value) =>
        String(value ?? '')
          .toLowerCase()
          .includes(query)
      )

      const matchesCategory =
        category === 'ALL' ||
        element.category === category

      const matchesValidity =
        validity === 'ALL' ||
        (validity === 'VALID' &&
          element.locator_valid === true) ||
        (validity === 'INVALID' &&
          element.locator_valid === false)

      return (
        matchesSearch &&
        matchesCategory &&
        matchesValidity
      )
    }
  )

  async function copyLocator(locator) {
    if (!locator) return

    try {
      await navigator.clipboard.writeText(locator)

      toast.success('Locator copied successfully.')
    } catch {
      toast.error(
        'Unable to copy. Select the locator manually.'
      )
    }
  }

  const inputClass =
    'rounded-xl border border-border bg-sidebar px-3 py-3 text-sm outline-none focus:border-brand'

  return (
    <section className="min-w-0 rounded-2xl border border-border bg-panel p-6">

      <div className="flex items-center gap-3">

        <div className="rounded-xl bg-brand/15 p-3 text-brand-light">
          <Table2 size={24} />
        </div>

        <div>
          <h2 className="text-xl font-semibold">
            Detected Elements
          </h2>

          <p className="mt-1 text-xs text-text-secondary">
            Inspect elements and automation locators.
          </p>
        </div>

      </div>

      <div className="mt-6 flex flex-col gap-3 xl:flex-row">

        <div className="relative flex-1">

          <Search
            size={17}
            className="absolute left-3 top-1/2 -translate-y-1/2 text-text-secondary"
          />

          <input
            type="search"
            aria-label="Search elements"
            value={search}
            onChange={(event) =>
              setSearch(event.target.value)
            }
            placeholder="Search elements or locators..."
            className={`${inputClass} w-full pl-10`}
          />

        </div>

        <select
          aria-label="Filter element category"
          value={category}
          onChange={(event) =>
            setCategory(event.target.value)
          }
          className={inputClass}
        >
          <option value="ALL">
            All Categories
          </option>

          {categories.map((item) => (
            <option key={item} value={item}>
              {item.replace(/_/g, ' ')}
            </option>
          ))}
        </select>

        <select
          aria-label="Filter locator validity"
          value={validity}
          onChange={(event) =>
            setValidity(event.target.value)
          }
          className={inputClass}
        >
          <option value="ALL">
            All Locators
          </option>

          <option value="VALID">
            Valid Locators
          </option>

          <option value="INVALID">
            Invalid Locators
          </option>
        </select>

      </div>

      <div className="mt-4 flex items-center justify-between">

        <p className="text-xs text-text-secondary">
          Showing {filteredElements.length} of{' '}
          {elements.length} elements
        </p>

        <button
          onClick={() => {
            setSearch('')
            setCategory('ALL')
            setValidity('ALL')
          }}
          className="text-xs text-brand-light"
        >
          Clear Filters
        </button>

      </div>

      <div className="mt-5 overflow-x-auto">

        <table className="w-full min-w-[850px] text-left text-sm">

          <thead className="bg-sidebar text-xs text-text-secondary">

            <tr>
              {[
                'Element ID',
                'Element Name',
                'Category',
                'Primary Locator',
                'Validity',
                'Required',
                'State',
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

          <tbody>

            {filteredElements.map((element) => (
              <tr
                key={element.element_id}
                className="border-b border-border hover:bg-panel-hover"
              >

                <td className="px-4 py-4 text-xs text-text-secondary">
                  {element.element_id}
                </td>

                <td className="px-4 py-4 font-medium">
                  {element.label ||
                    element.text ||
                    element.name ||
                    element.id ||
                    'Unnamed element'}
                </td>

                <td className="px-4 py-4 capitalize text-text-secondary">
                  {element.category?.replace(/_/g, ' ')}
                </td>

                <td className="px-4 py-4">

                  <div className="flex items-center gap-2">

                    <code className="max-w-56 break-all text-xs text-brand-light">
                      {element.primary_locator || '—'}
                    </code>

                    <button
                      disabled={!element.primary_locator}
                      onClick={() =>
                        copyLocator(element.primary_locator)
                      }
                      title="Copy locator"
                      aria-label={`Copy locator for ${element.element_id}`}
                      className="rounded-lg bg-sidebar p-2 text-text-secondary hover:text-brand-light"
                    >
                      <Copy size={15} />
                    </button>

                  </div>

                </td>

                <td className="px-4 py-4">

                  {element.locator_valid === true ? (
                    <span className="flex items-center gap-1 text-xs text-success">
                      <CheckCircle2 size={15} />
                      Valid
                    </span>
                  ) : element.locator_valid === false ? (
                    <span className="flex items-center gap-1 text-xs text-danger">
                      <XCircle size={15} />
                      Invalid
                    </span>
                  ) : (
                    <span className="text-xs text-text-secondary">
                      Unknown
                    </span>
                  )}

                </td>

                <td className="px-4 py-4 text-xs">
                  {element.required === true
                    ? 'Yes'
                    : element.required === false
                      ? 'No'
                      : 'Unknown'}
                </td>

                <td className="px-4 py-4">

                  <span className={`text-xs ${
                    element.enabled === true
                      ? 'text-success'
                      : 'text-text-secondary'
                  }`}>
                    {element.enabled === true
                      ? 'Enabled'
                      : element.enabled === false
                        ? 'Disabled'
                        : 'Unknown'}
                  </span>

                  <p className="mt-1 text-xs text-text-secondary">
                    {element.visible === true
                      ? 'Visible'
                      : element.visible === false
                        ? 'Hidden'
                        : 'Unknown'}
                  </p>

                </td>

                <td className="px-4 py-4">

                  <button
                    onClick={() => onInspect(element)}
                    title="Inspect element"
                    aria-label={`Inspect ${element.element_id}`}
                    className="rounded-lg bg-brand/10 p-2.5 text-brand-light hover:bg-brand/20"
                  >
                    <Eye size={18} />
                  </button>

                </td>

              </tr>
            ))}

          </tbody>

        </table>

        {filteredElements.length === 0 && (
          <div className="py-12 text-center text-sm text-text-secondary">
            No matching elements found.
          </div>
        )}

      </div>

    </section>
  )
}

export default ElementTable
