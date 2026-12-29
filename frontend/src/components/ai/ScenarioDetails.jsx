
import {
  useEffect,
  useRef,
} from 'react'

import {
  FileSearch,
  X,
  ShieldAlert,
  Target,
  Layers,
} from 'lucide-react'

function ScenarioDetails({
  scenario,
  elements = [],
  onClose,
}) {

  const dialogRef = useRef(null)

  useEffect(() => {

    const dialog = dialogRef.current

    if (!dialog) {
      return
    }

    if (!dialog.open) {
      dialog.showModal()
    }

    return () => {

      if (dialog.open) {
        dialog.close()
      }

    }

  }, [])

  if (!scenario) {
    return null
  }

  const relatedElements = Array.isArray(
    scenario.related_elements
  )
    ? scenario.related_elements
    : []

  const metadata = [

    {
      label: 'Scenario ID',
      value: scenario.scenario_id,
    },

    {
      label: 'Scenario Type',
      value: scenario.type,
    },

    {
      label: 'Testing Technique',
      value: scenario.technique,
    },

    {
      label: 'Priority',
      value: scenario.priority,
    },

    {
      label: 'Review Status',
      value: scenario.approval_status,
    },

    {
      label: 'Requires Review',
      value:
        scenario.requires_review === true
          ? 'Yes'
          : scenario.requires_review === false
            ? 'No'
            : 'Not specified',
    },

  ]

  return (

    <dialog
      ref={dialogRef}
      aria-labelledby="scenario-dialog-title"
      onCancel={(event) => {

        event.preventDefault()
        onClose()

      }}
      className="fixed inset-0 m-auto max-h-[90vh] w-[calc(100%-2rem)] max-w-3xl overflow-y-auto rounded-2xl border border-border bg-panel p-0 text-text-primary shadow-2xl backdrop:bg-black/70"
    >

      {/* Dialog header */}

      <div className="sticky top-0 z-10 flex items-center gap-3 border-b border-border bg-panel p-6">

        <div className="rounded-xl bg-brand/15 p-3 text-brand-light">

          <FileSearch size={24} />

        </div>

        <div className="min-w-0 flex-1">

          <h2
            id="scenario-dialog-title"
            className="text-xl font-semibold"
          >

            Scenario Details

          </h2>

          <p className="mt-1 text-xs text-text-secondary">

            Inspect AI-generated scenario information.

          </p>

        </div>

        <button
          type="button"
          onClick={onClose}
          aria-label="Close scenario details"
          className="rounded-lg p-2 text-text-secondary hover:bg-panel-hover"
        >

          <X size={22} />

        </button>

      </div>

      <div className="space-y-6 p-6">

        {/* Scenario title */}

        <div>

          <p className="font-mono text-xs text-brand-light">

            {scenario.scenario_id}

          </p>

          <h3 className="mt-2 text-xl font-semibold leading-relaxed">

            {scenario.title}

          </h3>

        </div>

        {/* Scenario metadata */}

        <div className="grid gap-3 sm:grid-cols-2">

          {metadata.map((item) => (

            <div
              key={item.label}
              className="rounded-xl border border-border bg-sidebar p-4"
            >

              <p className="text-xs text-text-secondary">

                {item.label}

              </p>

              <p className="mt-2 break-words text-sm font-medium">

                {item.value || 'Not specified'}

              </p>

            </div>

          ))}

        </div>

        {/* Description */}

        <div>

          <h3 className="mb-3 text-sm font-semibold">

            Scenario Description

          </h3>

          <div className="whitespace-pre-wrap rounded-xl border border-border bg-sidebar p-4 text-sm leading-relaxed text-text-secondary">

            {scenario.description ||
              'No description provided.'}

          </div>

        </div>

        {/* Related elements */}

        <div>

          <h3 className="mb-3 flex items-center gap-2 text-sm font-semibold">

            <Layers
              size={18}
              className="text-brand-light"
            />

            Related Website Elements

          </h3>

          <div className="space-y-3">

            {relatedElements.map(
              (elementId, index) => {

                const element = elements.find(
                  (item) =>
                    item.element_id === elementId
                )

                return (

                  <div
                    key={`${elementId}-${index}`}
                    className="rounded-xl border border-border bg-sidebar p-4"
                  >

                    <p className="font-mono text-xs text-brand-light">

                      {String(elementId)}

                    </p>

                    {element ? (

                      <>

                        <p className="mt-2 text-sm font-medium">

                          {element.label ||
                            element.text ||
                            element.name ||
                            element.category}

                        </p>

                        <p className="mt-1 break-all font-mono text-xs text-text-secondary">

                          {element.locator ||
                            'No locator available'}

                        </p>

                      </>

                    ) : (

                      <p className="mt-2 text-xs text-text-secondary">

                        Element metadata unavailable.

                      </p>

                    )}

                  </div>

                )

              }
            )}

            {relatedElements.length === 0 && (

              <p className="text-sm text-text-secondary">

                No related elements specified.

              </p>

            )}

          </div>

        </div>

        {/* Expected behaviour */}

        <div>

          <h3 className="mb-3 flex items-center gap-2 text-sm font-semibold">

            <Target
              size={18}
              className="text-brand-light"
            />

            Expected Behaviour

          </h3>

          <div className="whitespace-pre-wrap rounded-xl border border-brand/20 bg-brand/5 p-4 text-sm leading-relaxed">

            {scenario.expected_behavior ||
              'Expected behaviour not specified.'}

          </div>

        </div>

        {/* Review notice */}

        <div className="flex items-start gap-3 rounded-xl border border-warning/20 bg-warning/5 p-4">

          <ShieldAlert
            size={24}
            className="shrink-0 text-warning"
          />

          <div>

            <p className="text-sm font-semibold text-warning">

              Human Review Required

            </p>

            <p className="mt-2 text-xs leading-relaxed text-text-secondary">

              This scenario was generated by AI.
              Verify its requirements, expected
              behaviour and related elements before
              using the generated test cases.

            </p>

          </div>

        </div>

        <button
          type="button"
          onClick={onClose}
          className="w-full rounded-xl border border-border bg-sidebar px-4 py-3 text-sm font-medium hover:bg-panel-hover"
        >

          Close Details

        </button>

      </div>

    </dialog>

  )

}

export default ScenarioDetails
