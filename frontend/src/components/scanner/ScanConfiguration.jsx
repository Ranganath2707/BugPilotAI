
import { useState } from 'react'

import {
  Settings2,
  Globe,
  ShieldCheck,
  ScanLine,
  LoaderCircle,
  AlertCircle,
  FolderKanban,
} from 'lucide-react'

const ALLOWED_URLS = new Set([
  'http://127.0.0.1:8000/registration.html',
  'https://www.saucedemo.com/',
])

function ScanConfiguration({
  projects,
  projectsLoading,
  scanning,
  onScan,
}) {
  const [projectId, setProjectId] = useState('')
  const [headless, setHeadless] = useState(true)
  const [authorized, setAuthorized] = useState(false)

  const activeProjects = projects.filter(
    (project) => project.status === 'ACTIVE'
  )

  const selectedProject = activeProjects.find(
    (project) =>
      String(project.id) === projectId
  )

  const websiteUrl =
    selectedProject?.website_url || ''

  const supported =
    ALLOWED_URLS.has(websiteUrl)

  const canScan =
    Boolean(selectedProject) &&
    supported &&
    authorized &&
    !scanning &&
    !projectsLoading

  async function handleSubmit(event) {
    event.preventDefault()

    if (!canScan) return

    try {
      await onScan({
        project_id: selectedProject.id,
        url: websiteUrl,
        headless,
        authorized,
      })
    } catch {
      // The scanner hook manages API errors.
    }
  }

  const inputClass =
    'w-full rounded-xl border border-border bg-sidebar px-4 py-3 text-sm outline-none focus:border-brand disabled:opacity-60'

  return (
    <section className="rounded-2xl border border-border bg-panel p-6">

      <div className="flex items-center gap-3">

        <div className="rounded-xl bg-brand/15 p-3 text-brand-light">
          <Settings2 size={24} />
        </div>

        <div>
          <h2 className="text-xl font-semibold">
            Scan Configuration
          </h2>

          <p className="mt-1 text-xs text-text-secondary">
            Configure your authorized testing target.
          </p>
        </div>

      </div>

      <form
        onSubmit={handleSubmit}
        className="mt-6 space-y-5"
      >

        <div>

          <label
            htmlFor="scan-project"
            className="mb-2 flex items-center gap-2 text-sm font-medium"
          >
            <FolderKanban size={17} />
            Active Project *
          </label>

          <select
            id="scan-project"
            value={projectId}
            disabled={scanning || projectsLoading}
            onChange={(event) => {
              setProjectId(event.target.value)
              setAuthorized(false)
            }}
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
                Create or activate a project before scanning.
              </p>
            )}

        </div>

        <div>

          <label
            htmlFor="scan-url"
            className="mb-2 flex items-center gap-2 text-sm font-medium"
          >
            <Globe size={17} />
            Target Website URL
          </label>

          <input
            id="scan-url"
            type="text"
            value={websiteUrl}
            readOnly
            placeholder="Select a project first"
            className={inputClass}
          />

          <p className="mt-2 text-xs text-text-secondary">
            The URL is retrieved from the selected project.
          </p>

        </div>

        {selectedProject && !supported && (
          <div
            role="alert"
            className="flex items-start gap-2 rounded-xl border border-warning/30 bg-warning/5 p-4 text-sm text-warning"
          >
            <AlertCircle
              size={19}
              className="shrink-0"
            />

            Only the approved registration demo and
            SauceDemo websites are currently supported.
          </div>
        )}

        <div className="space-y-4 border-t border-border pt-5">

          <label className="flex items-start gap-3">

            <input
              type="checkbox"
              checked={headless}
              disabled={scanning}
              onChange={(event) =>
                setHeadless(event.target.checked)
              }
              className="mt-1 size-4 accent-purple-600"
            />

            <div>
              <p className="text-sm font-medium">
                Run in headless mode
              </p>

              <p className="mt-1 text-xs text-text-secondary">
                Scan without displaying the browser window.
              </p>
            </div>

          </label>

          <div className="rounded-xl border border-brand/20 bg-brand/5 p-4">

            <label className="flex items-start gap-3">

              <input
                type="checkbox"
                checked={authorized}
                disabled={
                  scanning ||
                  !selectedProject ||
                  !supported
                }
                onChange={(event) =>
                  setAuthorized(event.target.checked)
                }
                className="mt-1 size-4 accent-purple-600"
              />

              <div>

                <p className="flex items-center gap-2 text-sm font-medium">

                  <ShieldCheck
                    size={17}
                    className="text-brand-light"
                  />

                  Authorization Confirmation

                </p>

                <p className="mt-2 text-xs leading-relaxed text-text-secondary">
                  I confirm that I have permission to
                  scan and test this website.
                </p>

              </div>

            </label>

          </div>

        </div>

        <button
          type="submit"
          disabled={!canScan}
          className="flex w-full items-center justify-center gap-3 rounded-xl bg-brand px-5 py-4 font-medium text-white hover:bg-brand-dark disabled:opacity-40"
        >

          {scanning ? (
            <LoaderCircle
              size={21}
              className="animate-spin"
            />
          ) : (
            <ScanLine size={21} />
          )}

          {scanning
            ? 'Scanning Website...'
            : 'Start Website Scan'}

        </button>

        {scanning && (
          <div
            role="status"
            className="rounded-xl bg-sidebar p-4 text-center"
          >

            <p className="text-sm text-brand-light">
              Website scan in progress
            </p>

            <p className="mt-2 text-xs text-text-secondary">
              Discovering elements, generating locators
              and extracting validation rules.
              Please wait.
            </p>

          </div>
        )}

      </form>

    </section>
  )
}

export default ScanConfiguration
