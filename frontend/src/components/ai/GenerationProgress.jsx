
import {
  ScanLine,
  Sparkles,
  Database,
  ClipboardCheck,
  ChartPie,
  CheckCircle2,
  Circle,
  LoaderCircle,
} from 'lucide-react'


function GenerationProgress({

  activeOperation,
  processedScan,
  scenarioResult,
  testDataResult,
  testCaseResult,
  coverageResult,

}) {

  const stages = [

    {
      id: 'PREPROCESSING',
      title: 'Scan Preprocessing',
      description:
        'Prepare website elements and validation rules.',
      icon: ScanLine,
      completed: Boolean(processedScan),
    },

    {
      id: 'GENERATING_SCENARIOS',
      title: 'Scenario Generation',
      description:
        'Generate AI-powered testing scenarios.',
      icon: Sparkles,
      completed: Boolean(scenarioResult),
    },

    {
      id: 'GENERATING_TEST_DATA',
      title: 'Test Data Generation',
      description:
        'Prepare boundary and equivalence partition values.',
      icon: Database,
      completed: Boolean(testDataResult),
    },

    {
      id: 'GENERATING_TEST_CASES',
      title: 'Test Case Generation',
      description:
        'Generate manual and automation instructions.',
      icon: ClipboardCheck,
      completed: Boolean(testCaseResult),
    },

    {
      id: 'ANALYZING_COVERAGE',
      title: 'Coverage Analysis',
      description:
        'Measure scenario coverage and identify gaps.',
      icon: ChartPie,
      completed: Boolean(coverageResult),
    },

  ]

  const completedCount = stages.filter(
    (stage) => stage.completed
  ).length

  const progress = Math.round(
    (completedCount / stages.length) * 100
  )

  return (

    <section className="rounded-2xl border border-border bg-panel p-6">

      {/* Header */}

      <div className="flex items-center justify-between gap-3">

        <div>

          <h2 className="text-lg font-semibold">

            Generation Progress

          </h2>

          <p className="mt-1 text-xs text-text-secondary">

            {completedCount} of {stages.length} stages completed

          </p>

        </div>

        <span className="text-2xl font-bold text-brand-light">

          {progress}%

        </span>

      </div>

      {/* Progress bar */}

      <div
        role="progressbar"
        aria-label="Generation stages completed"
        aria-valuemin={0}
        aria-valuemax={100}
        aria-valuenow={progress}
        className="mt-5 h-3 overflow-hidden rounded-full bg-sidebar"
      >

        <div
          className="h-full rounded-full bg-gradient-to-r from-brand-dark to-brand-light transition-all duration-500"
          style={{
            width: `${progress}%`,
          }}
        />

      </div>

      {/* Workflow stages */}

      <div className="mt-6 space-y-3">

        {stages.map((stage, index) => {

          const Icon = stage.icon

          const isActive =
            activeOperation === stage.id

          return (

            <div
              key={stage.id}
              className={`flex items-center gap-4 rounded-xl border p-4 ${
                isActive
                  ? 'border-brand bg-brand/10'
                  : stage.completed
                    ? 'border-success/20 bg-success/5'
                    : 'border-border bg-sidebar'
              }`}
            >

              <div className={`rounded-xl p-3 ${
                isActive
                  ? 'bg-brand/20 text-brand-light'
                  : stage.completed
                    ? 'bg-success/10 text-success'
                    : 'bg-panel text-text-secondary'
              }`}>

                <Icon size={21} />

              </div>

              <div className="min-w-0 flex-1">

                <p className="text-sm font-medium">

                  {index + 1}. {stage.title}

                </p>

                <p className="mt-1 text-xs leading-relaxed text-text-secondary">

                  {stage.description}

                </p>

              </div>

              <div className="shrink-0">

                {isActive ? (

                  <LoaderCircle
                    size={22}
                    className="animate-spin text-brand-light"
                    aria-label="In progress"
                  />

                ) : stage.completed ? (

                  <CheckCircle2
                    size={22}
                    className="text-success"
                    aria-label="Completed"
                  />

                ) : (

                  <Circle
                    size={20}
                    className="text-text-secondary"
                    aria-label="Pending"
                  />

                )}

              </div>

            </div>

          )

        })}

      </div>

      {/* Status message */}

      <div
        aria-live="polite"
        className="mt-5 rounded-xl border border-border bg-sidebar p-4"
      >

        {activeOperation ? (

          <div className="flex items-center gap-3">

            <LoaderCircle
              size={18}
              className="shrink-0 animate-spin text-brand-light"
            />

            <p className="text-xs text-text-secondary">

              Processing current operation.
              Please wait until it finishes.

            </p>

          </div>

        ) : completedCount === stages.length ? (

          <div className="flex items-center gap-3">

            <CheckCircle2
              size={18}
              className="shrink-0 text-success"
            />

            <p className="text-xs text-success">

              All generation stages completed.
              Review the generated test cases before execution.

            </p>

          </div>

        ) : (

          <p className="text-xs text-text-secondary">

            Complete the remaining generation stages.

          </p>

        )}

      </div>

      <p className="mt-3 text-xs text-text-secondary">

        Progress represents completed workflow stages,
        not estimated AI processing time.

      </p>

    </section>

  )

}

export default GenerationProgress
