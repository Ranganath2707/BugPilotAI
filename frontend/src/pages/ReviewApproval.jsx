
import { useState, useEffect } from 'react'

import {
  ShieldCheck,
  CheckCircle2,
  XCircle,
  Clock,
  Download,
  LoaderCircle,
  AlertCircle,
  ClipboardCheck,
  ChevronDown,
  ChevronUp,
  Database,
} from 'lucide-react'

import { toast } from 'sonner'
import CorrectionDialog from '../components/review/CorrectionDialog'

import { useProjects } from '../hooks/useProjects'
import { useReview } from '../hooks/useReview'
import testCaseService from '../services/testCaseService'
import { getApiError } from '../services/api'


const INPUT_STYLE =
  'w-full rounded-lg border border-border bg-sidebar px-3 py-2.5 text-sm outline-none focus:border-brand disabled:opacity-50'


function StatCard({ title, value, icon: Icon, color }) {

  return (

    <div className="rounded-2xl border border-border bg-panel p-5">

      <div className="flex items-center justify-between gap-3">

        <div>

          <p className="text-xs text-text-secondary">
            {title}
          </p>

          <p className="mt-2 text-2xl font-bold">
            {value}
          </p>

        </div>

        <div className={`rounded-xl bg-sidebar p-3 ${color}`}>
          <Icon size={24} />
        </div>

      </div>

    </div>

  )

}


function ReviewCard({
  testCase,
  decision,
  onChange,
  disabled,
}) {

  const [expanded, setExpanded] = useState(false)

  const currentDecision =
    decision?.decision || 'PENDING'

  const statuses = [
    {
      value: 'APPROVED',
      label: 'Approve',
      icon: CheckCircle2,
      color: 'border-success/40 bg-success/10 text-success',
    },
    {
      value: 'REJECTED',
      label: 'Reject',
      icon: XCircle,
      color: 'border-danger/40 bg-danger/10 text-danger',
    },
    {
      value: 'PENDING',
      label: 'Pending',
      icon: Clock,
      color: 'border-warning/40 bg-warning/10 text-warning',
    },
  ]

  return (

    <article className="space-y-4 rounded-2xl border border-border bg-panel p-5">

      <header className="flex items-start justify-between gap-4">

        <div>

          <p className="font-mono text-xs text-brand-light">
            {testCase.test_case_id} â€¢ {testCase.scenario_id}
          </p>

          <h3 className="mt-2 font-semibold">
            {testCase.scenario}
          </h3>

          <div className="mt-3 flex flex-wrap gap-2 text-xs">

            <span className="rounded-full bg-sidebar px-3 py-1">
              {testCase.type}
            </span>

            <span className="rounded-full bg-sidebar px-3 py-1">
              {testCase.priority} Priority
            </span>

            <span className="rounded-full bg-brand/10 px-3 py-1 text-brand-light">
              {testCase.automation_supported
                ? 'Automation Ready'
                : 'Manual Only'}
            </span>

          </div>

        </div>

        <button
          type="button"
          aria-label="Toggle test case details"
          aria-expanded={expanded}
          onClick={() => setExpanded(!expanded)}
          className="rounded-lg border border-border p-2 hover:bg-panel-hover"
        >

          {expanded
            ? <ChevronUp size={20} />
            : <ChevronDown size={20} />}

        </button>

      </header>


      <section className="rounded-xl bg-sidebar p-4">

        <h4 className="text-xs font-semibold text-brand-light">
          Expected Result
        </h4>

        <p className="mt-2 text-sm leading-relaxed">
          {testCase.expected_result}
        </p>

      </section>


      {expanded && (

        <div className="space-y-4">

          <section className="rounded-xl border border-border bg-sidebar p-4">

            <h4 className="mb-3 text-sm font-semibold">
              Preconditions
            </h4>

            <ul className="list-disc space-y-2 pl-5 text-sm">

              {(testCase.preconditions || []).map((item, index) => (
                <li key={index}>{item}</li>
              ))}

            </ul>

          </section>


          <section className="rounded-xl border border-border bg-sidebar p-4">

            <h4 className="mb-3 text-sm font-semibold">
              Manual Test Steps
            </h4>

            <ol className="list-decimal space-y-2 pl-5 text-sm">

              {(testCase.manual_steps || []).map((step, index) => (
                <li key={index}>{step}</li>
              ))}

            </ol>

          </section>


          <section className="rounded-xl border border-border bg-sidebar p-4">

            <h4 className="mb-3 text-sm font-semibold">
              Test Data
            </h4>

            <pre className="overflow-x-auto whitespace-pre-wrap break-all text-xs">
              {JSON.stringify(testCase.test_data || {}, null, 2)}
            </pre>

          </section>


          <section className="rounded-xl border border-border bg-sidebar p-4">

            <h4 className="mb-3 text-sm font-semibold">
              Automation Steps
            </h4>

            {(testCase.steps || []).length === 0 ? (

              <p className="text-sm text-text-secondary">
                No automation steps available.
              </p>

            ) : (

              <div className="space-y-3">

                {testCase.steps.map((step, index) => (

                  <div
                    key={index}
                    className="rounded-lg bg-app-bg p-3"
                  >

                    <p className="mb-2 text-xs text-brand-light">
                      Step {index + 1}: {step.action}
                    </p>

                    <pre className="overflow-x-auto whitespace-pre-wrap break-all text-xs">
                      {JSON.stringify(step, null, 2)}
                    </pre>

                  </div>

                ))}

              </div>

            )}

          </section>

        </div>

      )}


      <label className="block space-y-2">

        <span className="text-xs text-text-secondary">
          Review Comments
        </span>

        <textarea
          rows={2}
          maxLength={2000}
          disabled={disabled}
          value={decision?.comments || ''}
          placeholder="Enter observations or reasons for rejection..."
          onChange={(event) => onChange({
            comments: event.target.value,
          })}
          className={INPUT_STYLE}
        />

      </label>


      <div className="grid grid-cols-3 gap-2">

        {statuses.map((status) => {

          const Icon = status.icon

          const selected =
            currentDecision === status.value

          return (

            <button
              key={status.value}
              type="button"
              disabled={disabled}
              aria-pressed={selected}
              onClick={() => onChange({
                decision: status.value,
              })}
              className={`flex items-center justify-center gap-2 rounded-lg border px-3 py-3 text-xs font-medium disabled:opacity-50 ${
                selected
                  ? status.color
                  : 'border-border bg-sidebar text-text-secondary hover:bg-panel-hover'
              }`}
            >

              <Icon size={16} />

              {status.label}

            </button>

          )

        })}

      </div>

    </article>

  )

}


function ReviewApproval() {

  const { projects } = useProjects()

  const {
    report,
    decisions,
    reviewResult,
    exportResult,
    activeOperation,
    busy,
    error,
    loadGeneration,
    updateDecision,
    submitReview,
    exportApprovedCases,
    resetReview,
  } = useReview()


  const [projectId, setProjectId] = useState('')
  const [generationId, setGenerationId] = useState('')
  const [generations, setGenerations] = useState([])
  const [reviewer, setReviewer] = useState('')
  const [correctionCase, setCorrectionCase] = useState(null)
  const [statusFilter, setStatusFilter] = useState('')
  const [generationsLoading, setGenerationsLoading] = useState(false)
  const [generationError, setGenerationError] = useState(null)


  // Retrieve generation IDs associated with the project

  useEffect(() => {

    if (!projectId) return

    const controller = new AbortController()

    async function loadGenerations() {

      setGenerationsLoading(true)
      setGenerationError(null)

      try {

        const generationMap = new Map()

        let page = 1
        let hasNext = true

        while (hasNext) {

          const result =
            await testCaseService.getTestCases(
              {
                project_id: projectId,
                page,
                page_size: 100,
              },
              controller.signal
            )

          for (const item of result.items || []) {

            if (!generationMap.has(item.generation_id)) {

              generationMap.set(item.generation_id, {
                id: item.generation_id,
                created_at: item.created_at,
                count: 0,
              })

            }

            generationMap.get(item.generation_id).count += 1

          }

          hasNext = result.has_next
          page += 1

        }

        if (!controller.signal.aborted) {

          setGenerations([...generationMap.values()])

        }

      } catch (err) {

        if (!controller.signal.aborted) {

          setGenerationError(getApiError(err))

        }

      } finally {

        if (!controller.signal.aborted) {

          setGenerationsLoading(false)

        }

      }

    }

    loadGenerations()

    return () => controller.abort()

  }, [projectId])


  function handleProjectChange(value) {

    resetReview()

    setProjectId(value)
    setGenerationId('')
    setGenerations([])
    setGenerationError(null)
    setGenerationsLoading(false)
    setStatusFilter('')

  }


  function handleGenerationChange(value) {

    resetReview()

    setGenerationId(value)
    setStatusFilter('')

  }


  async function handleLoad() {

    if (!projectId || !generationId) return

    const result = await loadGeneration(
      projectId,
      generationId
    )

    if (result) {

      toast.success(
        `${result.test_cases.length} test cases loaded.`
      )

    }

  }


  const testCases = report?.test_cases || []

  const approved = testCases.filter(
    (item) =>
      decisions[item.test_case_id]?.decision === 'APPROVED'
  ).length

  const rejected = testCases.filter(
    (item) =>
      decisions[item.test_case_id]?.decision === 'REJECTED'
  ).length

  const pending =
    testCases.length - approved - rejected

  const eligible = testCases.filter(
    (item) =>
      decisions[item.test_case_id]?.decision === 'APPROVED' &&
      item.automation_supported === true &&
      item.steps?.length > 0
  ).length


  const visibleCases = testCases.filter(
    (item) =>
      !statusFilter ||
      decisions[item.test_case_id]?.decision === statusFilter
  )


  async function handleSubmit() {

    if (!report || !reviewer.trim()) return

    const missingComments = testCases.some(
      (item) =>
        decisions[item.test_case_id]?.decision === 'REJECTED' &&
        !decisions[item.test_case_id]?.comments?.trim()
    )

    if (missingComments) {

      toast.error(
        'Enter a reason for every rejected test case.'
      )

      return

    }

    const confirmed = window.confirm(
      `Submit review?\n\nApproved: ${approved}\nRejected: ${rejected}\nPending: ${pending}\n\nThese decisions will be synchronized with PostgreSQL.`
    )

    if (!confirmed) return

    const result = await submitReview(
      projectId,
      reviewer
    )

    if (result) {

      toast.success('Review submitted successfully.')

    }

  }


  async function handleExport() {

    const result = await exportApprovedCases()

    if (result) {

      toast.success(
        `${result.total_approved_cases} approved automation cases exported.`
      )

    }

  }


  return (

    <div className="space-y-6">

      <header className="flex items-center gap-4">

        <div className="rounded-2xl bg-brand/15 p-4 text-brand-light">
          <ShieldCheck size={30} />
        </div>

        <div>

          <h1 className="text-2xl font-bold">
            Review & Approval
          </h1>

          <p className="mt-1 text-sm text-text-secondary">
            Inspect and approve AI-generated test cases before execution.
          </p>

        </div>

      </header>


      <div className="flex items-start gap-3 rounded-xl border border-warning/30 bg-warning/10 p-4">

        <ShieldCheck
          size={22}
          className="shrink-0 text-warning"
        />

        <div>

          <p className="text-sm font-semibold text-warning">
            Human Review Required
          </p>

          <p className="mt-1 text-xs leading-relaxed text-text-secondary">
            Verify the requirements, test data, locators,
            steps and expected results before approval.
            Approval does not mean the test has passed.
          </p>

        </div>

      </div>


      {(error || generationError) && (

        <div
          role="alert"
          className="flex items-start gap-3 rounded-xl border border-danger/30 bg-danger/10 p-4 text-sm text-danger"
        >

          <AlertCircle size={20} />

          {error || generationError}

        </div>

      )}


      <section className="space-y-5 rounded-2xl border border-border bg-panel p-5">

        <h2 className="font-semibold">
          Review Configuration
        </h2>

        <div className="grid gap-4 lg:grid-cols-2">

          <label className="space-y-2">

            <span className="text-xs text-text-secondary">
              Select Project
            </span>

            <select
              value={projectId}
              disabled={busy}
              onChange={(event) =>
                handleProjectChange(event.target.value)
              }
              className={INPUT_STYLE}
            >

              <option value="">
                Select a project
              </option>

              {projects
                .filter((project) => project.status === 'ACTIVE')
                .map((project) => (

                  <option key={project.id} value={project.id}>
                    {project.project_name}
                  </option>

                ))}

            </select>

          </label>


          <label className="space-y-2">

            <span className="text-xs text-text-secondary">
              Test Case Generation
            </span>

            <select
              value={generationId}
              disabled={busy || !projectId || generationsLoading}
              onChange={(event) =>
                handleGenerationChange(event.target.value)
              }
              className={INPUT_STYLE}
            >

              <option value="">

                {generationsLoading
                  ? 'Loading generations...'
                  : 'Select a generation'}

              </option>

              {generations.map((item) => (

                <option key={item.id} value={item.id}>

                  {item.count} cases â€” {
                    new Date(item.created_at).toLocaleString()
                  } â€” {item.id.slice(-8)}

                </option>

              ))}

            </select>

          </label>


          <label className="space-y-2">

            <span className="text-xs text-text-secondary">
              Reviewer Name
            </span>

            <input
              value={reviewer}
              maxLength={100}
              disabled={busy}
              placeholder="Enter reviewer name"
              onChange={(event) => setReviewer(event.target.value)}
              className={INPUT_STYLE}
            />

          </label>


          <button
            type="button"
            disabled={busy || !projectId || !generationId}
            onClick={handleLoad}
            className="flex items-center justify-center gap-2 self-end rounded-lg bg-brand px-4 py-3 text-sm font-medium text-white hover:bg-brand-dark disabled:opacity-40"
          >

            {activeOperation === 'LOADING'
              ? <LoaderCircle size={18} className="animate-spin" />
              : <ClipboardCheck size={18} />}

            Load Test Cases

          </button>

        </div>

      </section>


      {report && (

        <>

          <div className="grid gap-4 sm:grid-cols-2 xl:grid-cols-4">

            <StatCard
              title="Total Test Cases"
              value={testCases.length}
              icon={ClipboardCheck}
              color="text-brand-light"
            />

            <StatCard
              title="Approved"
              value={approved}
              icon={CheckCircle2}
              color="text-success"
            />

            <StatCard
              title="Rejected"
              value={rejected}
              icon={XCircle}
              color="text-danger"
            />

            <StatCard
              title="Pending Review"
              value={pending}
              icon={Clock}
              color="text-warning"
            />

          </div>


          <section className="rounded-2xl border border-border bg-panel p-5">

            <div className="flex justify-between gap-4">

              <h2 className="font-semibold">
                Review Progress
              </h2>

              <span className="text-sm text-brand-light">

                {testCases.length
                  ? Math.round(
                      (approved + rejected) /
                      testCases.length * 100
                    )
                  : 0}%

              </span>

            </div>

            <div className="mt-4 flex h-3 overflow-hidden rounded-full bg-sidebar">

              <div
                className="bg-success"
                style={{
                  width: `${approved / testCases.length * 100}%`,
                }}
              />

              <div
                className="bg-danger"
                style={{
                  width: `${rejected / testCases.length * 100}%`,
                }}
              />

            </div>

            <p className="mt-3 text-xs text-text-secondary">
              {eligible} cases currently eligible for automation export
              after successful submission.
            </p>

          </section>


          <section className="space-y-4">

            <div className="flex flex-wrap items-center justify-between gap-3">

              <h2 className="text-lg font-semibold">
                Test Case Review
              </h2>

              <select
                value={statusFilter}
                onChange={(event) => setStatusFilter(event.target.value)}
                className="rounded-lg border border-border bg-panel px-3 py-2 text-sm"
              >

                <option value="">All Cases</option>
                <option value="PENDING">Pending</option>
                <option value="APPROVED">Approved</option>
                <option value="REJECTED">Rejected</option>

              </select>

            </div>


            {visibleCases.length === 0 && (

              <p className="rounded-xl border border-border bg-panel p-6 text-center text-sm text-text-secondary">
                No cases match this filter.
              </p>

            )}


            {visibleCases.map((testCase) => (

              <div key={`${report.generation_id}:${testCase.test_case_id}`} className="space-y-2">

                <ReviewCard
                key={`${report.generation_id}:${testCase.test_case_id}`}
                testCase={testCase}
                decision={decisions[testCase.test_case_id]}
                disabled={busy}
                onChange={(changes) =>
                  updateDecision(
                    testCase.test_case_id,
                    changes
                  )
                }
              />

                <button
                  type="button"
                  disabled={busy}
                  onClick={() => setCorrectionCase(testCase)}
                  className="rounded-lg border border-brand/40 bg-brand/10 px-4 py-2 text-sm text-brand-light hover:bg-brand/20 disabled:opacity-40"
                >
                  Correct Test Case
                </button>

              </div>

            ))}

          </section>


          <section className="space-y-4 rounded-2xl border border-border bg-panel p-5">

            <h2 className="font-semibold">
              Submit Review
            </h2>

            <p className="text-sm text-text-secondary">
              All decisions, including pending cases,
              will be saved as a review report and synchronized
              with PostgreSQL.
            </p>

            <button
              type="button"
              disabled={busy || !reviewer.trim()}
              onClick={handleSubmit}
              className="flex items-center justify-center gap-2 rounded-lg bg-brand px-5 py-3 text-sm font-medium text-white hover:bg-brand-dark disabled:opacity-40"
            >

              {activeOperation === 'SUBMITTING'
                ? <LoaderCircle size={18} className="animate-spin" />
                : <ShieldCheck size={18} />}

              Submit Review

            </button>

          </section>

        </>

      )}


      {reviewResult && (

        <section className="space-y-4 rounded-2xl border border-success/30 bg-panel p-5">

          <div className="flex items-center gap-3 text-success">

            <CheckCircle2 size={24} />

            <h2 className="font-semibold">
              Review Saved Successfully
            </h2>

          </div>

          <p className="break-all font-mono text-xs text-text-secondary">
            {reviewResult.review_id}
          </p>

          <div className="flex items-center gap-2 text-sm text-success">

            <Database size={18} />

            PostgreSQL: {reviewResult.database?.status}

          </div>

          <div className="grid gap-3 sm:grid-cols-3">

            {[
              ['Approved', reviewResult.review_summary?.approved],
              ['Rejected', reviewResult.review_summary?.rejected],
              ['Pending', reviewResult.review_summary?.pending],
            ].map(([label, value]) => (

              <div
                key={label}
                className="rounded-xl bg-sidebar p-4"
              >

                <p className="text-xs text-text-secondary">
                  {label}
                </p>

                <p className="mt-2 text-xl font-bold">
                  {value}
                </p>

              </div>

            ))}

          </div>

          <button
            type="button"
            disabled={
              busy ||
              !reviewResult.review_summary?.eligible_for_automation
            }
            onClick={handleExport}
            className="flex items-center gap-2 rounded-lg bg-brand px-5 py-3 text-sm text-white hover:bg-brand-dark disabled:opacity-40"
          >

            {activeOperation === 'EXPORTING'
              ? <LoaderCircle size={18} className="animate-spin" />
              : <Download size={18} />}

            Export Approved Automation Cases

          </button>

        </section>

      )}


      {correctionCase && report && (
        <CorrectionDialog
          testCase={correctionCase}
          projectId={projectId}
          generationId={report.generation_id}
          reviewer={reviewer}
          onClose={() => setCorrectionCase(null)}
          onSuccess={async (result) => {
            setCorrectionCase(null)

            setGenerations((previous) => [
              {
                id: result.generation_id,
                count: result.test_cases.length,
                created_at: result.generated_at,
              },
              ...previous,
            ])

            setGenerationId(result.generation_id)
            setStatusFilter('')

            await loadGeneration(
              projectId,
              result.generation_id
            )
          }}
        />
      )}

      {exportResult && (

        <section className="space-y-3 rounded-2xl border border-success/30 bg-success/5 p-5">

          <div className="flex items-center gap-2 text-success">

            <CheckCircle2 size={22} />

            <h2 className="font-semibold">
              Approved Test Cases Exported
            </h2>

          </div>

          <p className="text-sm">
            Total exported cases: {exportResult.total_approved_cases}
          </p>

          <p className="break-all font-mono text-xs text-text-secondary">
            {exportResult.report_file}
          </p>

          <p className="text-xs text-text-secondary">
            The approved report is saved on the backend
            for use by the Test Execution module.
          </p>

        </section>

      )}

    </div>

  )

}


export default ReviewApproval

