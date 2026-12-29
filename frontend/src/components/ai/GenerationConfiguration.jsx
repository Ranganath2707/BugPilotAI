
import {
  Settings2,
  FolderKanban,
  ScanLine,
  ShieldCheck,
  LoaderCircle,
  AlertCircle,
  Globe,
} from 'lucide-react'

function GenerationConfiguration({
  projects = [],
  reports = [],
  projectsLoading = false,
  reportsLoading = false,
  configuration,
  onChange,
  onPreprocess,
  busy = false,
  activeOperation = null,
}) {

  const activeProjects = projects.filter(
    (project) => project.status === 'ACTIVE'
  )

  const selectedProject = activeProjects.find(
    (project) =>
      String(project.id) ===
      String(configuration.projectId)
  )

  const matchingReports = reports.filter(
    (report) =>
      selectedProject &&
      report.website_url ===
        selectedProject.website_url
  )

  const selectedScan = matchingReports.find(
    (report) =>
      report.scan_id === configuration.scanId
  )

  const extraLocators = [
    ...new Set(
      (configuration.extraLocators || '')
        .split('\n')
        .map((locator) => locator.trim())
        .filter(Boolean)
    ),
  ]

  const tooManyLocators =
    extraLocators.length > 20

  const canPreprocess =
    Boolean(selectedProject) &&
    Boolean(selectedScan) &&
    !busy &&
    !projectsLoading &&
    !reportsLoading

  function updateField(field, value) {

    onChange({
      ...configuration,
      [field]: value,
    })

  }

  function handleProjectChange(event) {

    onChange({
      ...configuration,
      projectId: event.target.value,
      scanId: '',
      allowAI: false,
      extraLocators: '',
    })

  }

  function handleScanChange(event) {

    onChange({
      ...configuration,
      scanId: event.target.value,
      allowAI: false,
      extraLocators: '',
    })

  }

  async function handleSubmit(event) {

    event.preventDefault()

    if (!canPreprocess) {
      return
    }

    await onPreprocess(
      selectedScan.scan_id
    )

  }

  const inputClass =
    'w-full rounded-xl border border-border ' +
    'bg-sidebar px-4 py-3 text-sm outline-none ' +
    'focus:border-brand disabled:opacity-50'

  return (

    <section className="rounded-2xl border border-border bg-panel p-6">

      <div className="flex items-center gap-3">

        <div className="rounded-xl bg-brand/15 p-3 text-brand-light">

          <Settings2 size={24} />

        </div>

        <div>

          <h2 className="text-xl font-semibold">
            Generation Configuration
          </h2>

          <p className="mt-1 text-xs text-text-secondary">
            Configure your intelligent testing workflow.
          </p>

        </div>

      </div>

      <form
        onSubmit={handleSubmit}
        className="mt-6 space-y-6"
      >

        {/* Project selection */}

        <div>

          <label
            htmlFor="ai-project"
            className="mb-2 flex items-center gap-2 text-sm font-medium"
          >

            <FolderKanban size={17} />

            Active Project

          </label>

          <select
            id="ai-project"
            value={configuration.projectId}
            onChange={handleProjectChange}
            disabled={busy || projectsLoading}
            className={inputClass}
          >

            <option value="">
              {projectsLoading
                ? 'Loading projects...'
                : 'Select an active project'}
            </option>

            {activeProjects.map((project) => (

              <option
                key={project.id}
                value={project.id}
              >

                {project.project_name}

              </option>

            ))}

          </select>

          {!projectsLoading &&
            activeProjects.length === 0 && (

              <p className="mt-2 text-xs text-warning">
                No active projects available.
                Create or activate a project first.
              </p>

            )}

        </div>

        {/* Application URL */}

        {selectedProject && (

          <div className="rounded-xl border border-border bg-sidebar p-4">

            <p className="flex items-center gap-2 text-xs text-text-secondary">

              <Globe size={15} />

              Application URL

            </p>

            <p className="mt-2 break-all text-sm text-brand-light">

              {selectedProject.website_url}

            </p>

          </div>

        )}

        {/* Website scan selection */}

        <div>

          <label
            htmlFor="ai-scan"
            className="mb-2 flex items-center gap-2 text-sm font-medium"
          >

            <ScanLine size={17} />

            Website Scan

          </label>

          <select
            id="ai-scan"
            value={configuration.scanId}
            onChange={handleScanChange}
            disabled={
              busy ||
              reportsLoading ||
              !selectedProject
            }
            className={inputClass}
          >

            <option value="">

              {reportsLoading
                ? 'Loading scans...'
                : 'Select a website scan'}

            </option>

            {matchingReports.map((report) => (

              <option
                key={report.scan_id}
                value={report.scan_id}
              >

                {report.page_title || 'Website Scan'}

                {' | '}

                {report.scan_date
                  ? new Date(
                      report.scan_date
                    ).toLocaleString()
                  : report.scan_id}

              </option>

            ))}

          </select>

          <p className="mt-2 text-xs leading-relaxed text-text-secondary">

            Scans are filtered by application URL.
            Project ownership is validated by the
            backend during AI generation.

          </p>

          {selectedProject &&
            !reportsLoading &&
            matchingReports.length === 0 && (

              <div className="mt-3 flex gap-2 rounded-xl border border-warning/20 bg-warning/10 p-3 text-xs text-warning">

                <AlertCircle
                  size={17}
                  className="shrink-0"
                />

                No matching scan reports found.
                Complete a website scan first.

              </div>

            )}

        </div>

        {/* Scan summary */}

        {selectedScan && (

          <div className="grid grid-cols-2 gap-3">

            <div className="rounded-xl border border-border bg-sidebar p-4">

              <p className="text-xs text-text-secondary">
                Detected Elements
              </p>

              <p className="mt-2 text-2xl font-bold text-brand-light">

                {selectedScan.summary
                  ?.total_elements ?? '—'}

              </p>

            </div>

            <div className="rounded-xl border border-border bg-sidebar p-4">

              <p className="text-xs text-text-secondary">
                Locator Coverage
              </p>

              <p className="mt-2 text-2xl font-bold text-success">

                {selectedScan.summary
                  ?.locator_coverage_percentage
                  != null
                  ? `${selectedScan.summary.locator_coverage_percentage}%`
                  : '—'}

              </p>

            </div>

          </div>

        )}

        {/* Scenario count */}

        <div>

          <div className="mb-3 flex items-center justify-between">

            <label
              htmlFor="scenario-count"
              className="text-sm font-medium"
            >

              Number of Test Scenarios

            </label>

            <span className="rounded-lg bg-brand/15 px-3 py-1 font-semibold text-brand-light">

              {configuration.maxScenarios}

            </span>

          </div>

          <input
            id="scenario-count"
            type="range"
            min={1}
            max={50}
            step={1}
            value={configuration.maxScenarios}
            disabled={busy}
            onChange={(event) =>
              updateField(
                'maxScenarios',
                Number(event.target.value)
              )
            }
            className="w-full accent-purple-500"
          />

          <div className="mt-1 flex justify-between text-xs text-text-secondary">

            <span>1</span>
            <span>50</span>

          </div>

        </div>

        {/* Test case count */}

        <div>

          <div className="mb-3 flex items-center justify-between">

            <label
              htmlFor="case-count"
              className="text-sm font-medium"
            >

              Number of Test Cases

            </label>

            <span className="rounded-lg bg-brand/15 px-3 py-1 font-semibold text-brand-light">

              {configuration.maxCases}

            </span>

          </div>

          <input
            id="case-count"
            type="range"
            min={1}
            max={30}
            step={1}
            value={configuration.maxCases}
            disabled={busy}
            onChange={(event) =>
              updateField(
                'maxCases',
                Number(event.target.value)
              )
            }
            className="w-full accent-purple-500"
          />

          <div className="mt-1 flex justify-between text-xs text-text-secondary">

            <span>1</span>
            <span>30</span>

          </div>

        </div>

        {/* Extra locators */}

        <div>

          <label
            htmlFor="extra-locators"
            className="mb-2 block text-sm font-medium"
          >

            Additional Verified Locators

          </label>

          <textarea
            id="extra-locators"
            value={configuration.extraLocators}
            disabled={busy}
            rows={4}
            placeholder="Enter one verified CSS locator per line"
            onChange={(event) =>
              updateField(
                'extraLocators',
                event.target.value
              )
            }
            className={inputClass}
          />

          <div className="mt-2 flex justify-between gap-3 text-xs">

            <span className="text-text-secondary">

              Only include manually verified locators.

            </span>

            <span className={
              tooManyLocators
                ? 'text-danger'
                : 'text-text-secondary'
            }>

              {extraLocators.length} / 20

            </span>

          </div>

          {tooManyLocators && (

            <p className="mt-2 text-xs text-danger">

              A maximum of 20 unique extra locators
              is supported.

            </p>

          )}

          {selectedProject?.website_url ===
            'http://127.0.0.1:8000/registration.html' && (

              <button
                type="button"
                disabled={busy}
                onClick={() =>
                  updateField(
                    'extraLocators',
                    [
                      ...new Set([
                        ...extraLocators,
                        '#message',
                      ]),
                    ].join('\n')
                  )
                }
                className="mt-3 text-xs font-medium text-brand-light hover:underline"
              >

                Add Registration Success Message Locator

              </button>

            )}

        </div>

        {/* AI permission */}

        <div className="rounded-xl border border-brand/20 bg-brand/5 p-4">

          <div className="flex items-center gap-2 text-sm font-semibold text-brand-light">

            <ShieldCheck size={20} />

            AI Processing Permission

          </div>

          <label className="mt-4 flex cursor-pointer items-start gap-3">

            <input
              type="checkbox"
              checked={configuration.allowAI}
              disabled={busy}
              onChange={(event) =>
                updateField(
                  'allowAI',
                  event.target.checked
                )
              }
              className="mt-1 h-4 w-4 accent-purple-500"
            />

            <span className="text-xs leading-relaxed text-text-secondary">

              I authorize sending website metadata
              and business requirements to Gemini AI
              for test generation. I confirm that
              the submitted information does not
              contain confidential data or credentials.

            </span>

          </label>

        </div>

        {/* Preprocessing button */}

        <button
          type="submit"
          disabled={!canPreprocess}
          className="flex w-full items-center justify-center gap-2 rounded-xl bg-brand px-5 py-3.5 text-sm font-semibold text-white transition-colors hover:bg-brand-dark disabled:cursor-not-allowed disabled:opacity-50"
        >

          {activeOperation === 'PREPROCESSING' ? (

            <>

              <LoaderCircle
                size={19}
                className="animate-spin"
              />

              Preprocessing Website...

            </>

          ) : (

            <>

              <ScanLine size={19} />

              Preprocess Website Scan

            </>

          )}

        </button>

        <p className="text-center text-xs text-text-secondary">

          Preprocessing runs locally and does not
          require a Gemini API request.

        </p>

      </form>

    </section>

  )

}

export default GenerationConfiguration
