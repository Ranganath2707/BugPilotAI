
import { useEffect, useRef } from 'react'

import {
  ScanSearch,
  X,
  Copy,
  Crosshair,
  ShieldCheck,
  List,
} from 'lucide-react'

import { toast } from 'sonner'

function formatLabel(value) {
  return value
    .replace(/_/g, ' ')
    .replace(/\b\w/g, (letter) =>
      letter.toUpperCase()
    )
}

function formatValue(value) {
  if (value === null || value === undefined || value === '') {
    return 'Not specified'
  }

  if (typeof value === 'boolean') {
    return value ? 'Yes' : 'No'
  }

  if (typeof value === 'object') {
    return JSON.stringify(value)
  }

  return String(value)
}

function ElementDetails({
  element,
  onClose,
}) {
  const dialogRef = useRef(null)

  useEffect(() => {
    const dialog = dialogRef.current

    if (dialog && !dialog.open) {
      dialog.showModal()
    }

    return () => {
      if (dialog?.open) {
        dialog.close()
      }
    }
  }, [])

  if (!element) return null

  const validation = element.validation || {}

  const attributes = {
    element_id: element.element_id,
    tag: element.tag,
    id: element.id,
    name: element.name,
    type: element.type,
    category: element.category,
    label: element.label,
    text: element.text,
    placeholder: element.placeholder,
    role: element.role,
    class_name: element.class_name,
    aria_label: element.aria_label,
    aria_required: element.aria_required,
    data_test: element.data_test,
    data_testid: element.data_testid,
    visible: element.visible,
    enabled: element.enabled,
    required: element.required,
  }

  const validationRules = Object.entries(
    validation
  ).filter(([key]) => key !== 'options')

  const options = Array.isArray(validation.options)
    ? validation.options
    : []

  const alternatives = Array.isArray(
    element.alternative_locators
  )
    ? element.alternative_locators
    : []

  async function copyLocator(locator) {
    if (!locator) return

    try {
      await navigator.clipboard.writeText(locator)

      toast.success('Locator copied successfully.')
    } catch {
      toast.error('Unable to copy locator.')
    }
  }

  return (
    <dialog
      ref={dialogRef}
      aria-labelledby="element-inspector-title"
      onCancel={(event) => {
        event.preventDefault()
        onClose()
      }}
      className="fixed inset-0 m-auto max-h-[90vh] w-[calc(100%-2rem)] max-w-3xl overflow-y-auto rounded-2xl border border-border bg-panel p-6 text-text-primary shadow-2xl backdrop:bg-black/70"
    >

      <div className="flex items-center gap-3">

        <div className="rounded-xl bg-brand/15 p-3 text-brand-light">
          <ScanSearch size={26} />
        </div>

        <div className="min-w-0 flex-1">

          <h2
            id="element-inspector-title"
            className="text-xl font-semibold"
          >
            Element Inspector
          </h2>

          <p className="mt-1 break-words text-sm text-text-secondary">
            {element.element_id} —{' '}
            {element.label ||
              element.text ||
              element.id ||
              'Unnamed element'}
          </p>

        </div>

        <button
          onClick={onClose}
          aria-label="Close element inspector"
          className="text-text-secondary hover:text-white"
        >
          <X size={24} />
        </button>

      </div>

      {/* Primary locator */}

      <section className="mt-6">

        <h3 className="mb-3 flex items-center gap-2 font-semibold">
          <Crosshair
            size={19}
            className="text-brand-light"
          />
          Primary Locator
        </h3>

        <div className="rounded-xl border border-border bg-sidebar p-4">

          <div className="flex items-center gap-3">

            <code className="flex-1 break-all text-sm text-brand-light">
              {element.primary_locator || 'Not available'}
            </code>

            <button
              disabled={!element.primary_locator}
              onClick={() =>
                copyLocator(element.primary_locator)
              }
              aria-label="Copy primary locator"
              className="rounded-lg bg-panel p-2 text-text-secondary hover:text-brand-light"
            >
              <Copy size={17} />
            </button>

          </div>

          <div className="mt-3 flex flex-wrap gap-4 text-xs">

            <span className={
              element.locator_valid === true
                ? 'text-success'
                : 'text-text-secondary'
            }>
              Valid: {formatValue(element.locator_valid)}
            </span>

            <span className="text-text-secondary">
              Strategy: {formatValue(element.locator_strategy)}
            </span>

          </div>

        </div>

      </section>

      {/* Alternative locators */}

      <section className="mt-6">

        <h3 className="mb-3 font-semibold">
          Alternative Locators
        </h3>

        <p className="mb-3 text-xs text-text-secondary">
          Alternative selectors may require separate validation.
        </p>

        {alternatives.length === 0 ? (
          <p className="rounded-xl bg-sidebar p-4 text-sm text-text-secondary">
            No alternative locators available.
          </p>
        ) : (
          <div className="space-y-2">

            {alternatives.map((locator, index) => (
              <div
                key={`${locator}-${index}`}
                className="flex items-center gap-3 rounded-xl bg-sidebar p-3"
              >

                <code className="flex-1 break-all text-xs text-brand-light">
                  {locator}
                </code>

                <button
                  onClick={() => copyLocator(locator)}
                  aria-label={`Copy alternative locator ${index + 1}`}
                  className="text-text-secondary hover:text-brand-light"
                >
                  <Copy size={16} />
                </button>

              </div>
            ))}

          </div>
        )}

      </section>

      {/* HTML attributes */}

      <section className="mt-6">

        <h3 className="mb-3 font-semibold">
          HTML Attributes
        </h3>

        <div className="grid grid-cols-1 gap-3 sm:grid-cols-2">

          {Object.entries(attributes).map(
            ([key, value]) => (
              <div
                key={key}
                className="rounded-xl bg-sidebar p-3"
              >

                <p className="text-xs text-text-secondary">
                  {formatLabel(key)}
                </p>

                <p className="mt-2 break-all text-sm">
                  {formatValue(value)}
                </p>

              </div>
            )
          )}

        </div>

      </section>

      {/* Validation rules */}

      <section className="mt-6">

        <h3 className="mb-3 flex items-center gap-2 font-semibold">

          <ShieldCheck
            size={19}
            className="text-brand-light"
          />

          Validation Rules

        </h3>

        <div className="overflow-hidden rounded-xl border border-border">

          {validationRules.length === 0 && (
            <p className="p-4 text-sm text-text-secondary">
              No validation metadata available.
            </p>
          )}

          {validationRules.map(([key, value]) => (
            <div
              key={key}
              className="grid grid-cols-2 gap-3 border-b border-border bg-sidebar px-4 py-3 last:border-b-0"
            >

              <span className="text-sm text-text-secondary">
                {formatLabel(key)}
              </span>

              <span className="break-all text-sm">
                {formatValue(value)}
              </span>

            </div>
          ))}

        </div>

      </section>

      {/* Dropdown options */}

      {options.length > 0 && (
        <section className="mt-6">

          <h3 className="mb-3 flex items-center gap-2 font-semibold">

            <List
              size={19}
              className="text-brand-light"
            />

            Dropdown Options ({options.length})

          </h3>

          <div className="overflow-x-auto">

            <table className="w-full text-left text-sm">

              <thead className="bg-sidebar text-text-secondary">
                <tr>
                  <th className="p-3">Text</th>
                  <th className="p-3">Value</th>
                  <th className="p-3">Disabled</th>
                </tr>
              </thead>

              <tbody>

                {options.map((option, index) => (
                  <tr
                    key={index}
                    className="border-b border-border"
                  >
                    <td className="p-3">
                      {formatValue(option.text)}
                    </td>

                    <td className="p-3">
                      {option.value === ''
                        ? '(Empty string)'
                        : formatValue(option.value)}
                    </td>

                    <td className="p-3">
                      {formatValue(option.disabled)}
                    </td>
                  </tr>
                ))}

              </tbody>

            </table>

          </div>

        </section>
      )}

      <div className="mt-6 flex justify-end border-t border-border pt-5">

        <button
          onClick={onClose}
          className="rounded-xl bg-brand px-5 py-3 text-sm font-medium text-white hover:bg-brand-dark"
        >
          Close Inspector
        </button>

      </div>

    </dialog>
  )
}

export default ElementDetails
