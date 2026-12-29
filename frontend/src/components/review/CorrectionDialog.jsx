
import { useState } from 'react'

import {
  X,
  Pencil,
  Save,
  AlertCircle,
  LoaderCircle,
} from 'lucide-react'

import { toast } from 'sonner'

import reviewService from '../../services/reviewService'
import { getApiError } from '../../services/api'


const INPUT_STYLE =
  'w-full rounded-lg border border-border bg-sidebar px-3 py-3 text-sm outline-none focus:border-brand disabled:opacity-50'


function CorrectionDialog({
  testCase,
  projectId,
  generationId,
  reviewer,
  onClose,
  onSuccess,
}) {

  const [manualSteps, setManualSteps] = useState(
    (testCase.manual_steps || []).join('\n')
  )

  const [automationSteps, setAutomationSteps] = useState(
    JSON.stringify(testCase.steps || [], null, 2)
  )

  const [testData, setTestData] = useState(
    JSON.stringify(testCase.test_data || {}, null, 2)
  )

  const [expectedResult, setExpectedResult] = useState(
    testCase.expected_result || ''
  )

  const [reason, setReason] = useState('')
  const [correctedBy, setCorrectedBy] = useState(reviewer || '')
  const [saving, setSaving] = useState(false)
  const [error, setError] = useState(null)


  async function handleSave() {

    if (saving) return

    setError(null)

    if (
      !correctedBy.trim() ||
      !reason.trim() ||
      !expectedResult.trim()
    ) {

      setError(
        'Corrector name, expected result and correction reason are required.'
      )

      return

    }

    let steps
    let parsedTestData

    try {

      steps = JSON.parse(automationSteps)
      parsedTestData = JSON.parse(testData)

    } catch {

      setError(
        'Automation steps and test data must contain valid JSON.'
      )

      return

    }

    if (
      !Array.isArray(steps) ||
      steps.length < 1 ||
      steps.length > 50 ||
      steps.some(
        (step) =>
          !step ||
          typeof step !== 'object' ||
          Array.isArray(step) ||
          typeof step.action !== 'string' ||
          Object.values(step).some(
            (value) => typeof value !== 'string'
          )
      )
    ) {

      setError('Invalid automation steps.')
      return

    }

    if (steps[0].action !== 'navigate') {

      setError('The first step must be navigate.')
      return

    }

    if (
      !steps.some(
        (step) => step.action.startsWith('assert_')
      )
    ) {

      setError('At least one assertion is required.')
      return

    }

    if (
      !parsedTestData ||
      typeof parsedTestData !== 'object' ||
      Array.isArray(parsedTestData) ||
      Object.values(parsedTestData).some(
        (value) => typeof value !== 'string'
      )
    ) {

      setError(
        'Test data must be a JSON object with string values.'
      )

      return

    }

    const manualStepList = manualSteps
      .split('\n')
      .map((step) => step.trim())
      .filter(Boolean)

    if (
      manualStepList.length < 1 ||
      manualStepList.length > 50
    ) {

      setError(
        'Enter between 1 and 50 manual test steps.'
      )

      return

    }

    const confirmed = window.confirm(
      'Create a corrected generation? The original generation will be preserved. All cases in the new generation will require fresh approval.'
    )

    if (!confirmed) return

    setSaving(true)

    try {

      const result = await reviewService.correctTestCases({

        project_id: Number(projectId),

        generation_id: generationId,

        corrected_by: correctedBy.trim(),

        corrections: [
          {
            test_case_id: testCase.test_case_id,

            steps,

            manual_steps: manualStepList,

            test_data: parsedTestData,

            expected_result: expectedResult.trim(),

            correction_reason: reason.trim(),
          },
        ],

      })

      if (
        !result.generation_id ||
        result.database?.status !== 'SAVED'
      ) {

        throw new Error(
          'Correction database persistence could not be verified.'
        )

      }

      toast.success(
        'Corrected generation saved successfully.'
      )

      onSuccess(result)

    } catch (err) {

      setError(
        err instanceof Error && !err.response
          ? err.message
          : getApiError(err)
      )

    } finally {

      setSaving(false)

    }

  }


  return (

    <div className="fixed inset-0 z-50 flex items-center justify-center bg-black/70 p-4 backdrop-blur-sm">

      <div
        role="dialog"
        aria-modal="true"
        aria-label="Correct test case"
        className="max-h-[90vh] w-full max-w-4xl overflow-y-auto rounded-2xl border border-border bg-panel"
      >

        <header className="sticky top-0 z-10 flex items-center justify-between border-b border-border bg-panel p-5">

          <div className="flex items-center gap-3">

            <Pencil className="text-brand-light" />

            <div>

              <h2 className="text-lg font-bold">
                Correct Test Case
              </h2>

              <p className="text-xs text-text-secondary">
                {testCase.test_case_id}
              </p>

            </div>

          </div>

          <button
            type="button"
            disabled={saving}
            onClick={onClose}
            aria-label="Close correction"
            className="rounded-lg p-2 hover:bg-panel-hover"
          >
            <X size={22} />
          </button>

        </header>


        <div className="space-y-5 p-5">

          <h3 className="font-semibold">
            {testCase.scenario}
          </h3>

          <div className="rounded-xl border border-warning/30 bg-warning/10 p-4 text-sm text-warning">

            Corrections create a new generation.
            All test cases in the new generation
            must be reviewed again.

          </div>

          {error && (

            <div
              role="alert"
              className="flex items-start gap-3 rounded-lg bg-danger/10 p-4 text-sm text-danger"
            >

              <AlertCircle size={20} />

              {error}

            </div>

          )}

          <label className="block space-y-2">

            <span className="text-sm font-medium">
              Corrected By
            </span>

            <input
              value={correctedBy}
              disabled={saving}
              maxLength={100}
              onChange={(event) =>
                setCorrectedBy(event.target.value)
              }
              className={INPUT_STYLE}
            />

          </label>


          <label className="block space-y-2">

            <span className="text-sm font-medium">
              Manual Test Steps — one per line
            </span>

            <textarea
              rows={7}
              disabled={saving}
              value={manualSteps}
              onChange={(event) =>
                setManualSteps(event.target.value)
              }
              className={INPUT_STYLE}
            />

          </label>


          <label className="block space-y-2">

            <span className="text-sm font-medium">
              Automation Steps — JSON
            </span>

            <textarea
              rows={14}
              spellCheck={false}
              disabled={saving}
              value={automationSteps}
              onChange={(event) =>
                setAutomationSteps(event.target.value)
              }
              className={`${INPUT_STYLE} font-mono`}
            />

          </label>


          <label className="block space-y-2">

            <span className="text-sm font-medium">
              Test Data — JSON
            </span>

            <textarea
              rows={6}
              spellCheck={false}
              disabled={saving}
              value={testData}
              onChange={(event) =>
                setTestData(event.target.value)
              }
              className={`${INPUT_STYLE} font-mono`}
            />

          </label>


          <label className="block space-y-2">

            <span className="text-sm font-medium">
              Expected Result
            </span>

            <textarea
              rows={4}
              maxLength={3000}
              disabled={saving}
              value={expectedResult}
              onChange={(event) =>
                setExpectedResult(event.target.value)
              }
              className={INPUT_STYLE}
            />

          </label>


          <label className="block space-y-2">

            <span className="text-sm font-medium">
              Correction Reason
            </span>

            <textarea
              rows={3}
              maxLength={2000}
              disabled={saving}
              value={reason}
              placeholder="Explain why this correction is necessary..."
              onChange={(event) =>
                setReason(event.target.value)
              }
              className={INPUT_STYLE}
            />

          </label>

        </div>


        <footer className="flex justify-end gap-3 border-t border-border p-5">

          <button
            type="button"
            disabled={saving}
            onClick={onClose}
            className="rounded-lg border border-border px-5 py-3 text-sm"
          >
            Cancel
          </button>

          <button
            type="button"
            disabled={saving}
            onClick={handleSave}
            className="flex items-center gap-2 rounded-lg bg-brand px-5 py-3 text-sm font-medium text-white hover:bg-brand-dark disabled:opacity-50"
          >

            {saving
              ? <LoaderCircle size={18} className="animate-spin" />
              : <Save size={18} />}

            Save Corrected Generation

          </button>

        </footer>

      </div>

    </div>

  )

}


export default CorrectionDialog
