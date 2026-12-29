
import { useState, useEffect } from 'react'

import {
  FolderKanban,
  X,
  Globe,
  CalendarDays,
  Clock,
  LoaderCircle,
  AlertCircle,
  Pencil,
} from 'lucide-react'

import { projectService } from '../../services/projectService'
import { getApiError } from '../../services/api'

function ProjectDetails({
  projectId,
  onClose,
  onEdit,
}) {
  const [project, setProject] = useState(null)
  const [loading, setLoading] = useState(true)
  const [error, setError] = useState(null)

  useEffect(() => {
    const controller = new AbortController()

    projectService
      .getProject(projectId, controller.signal)
      .then((result) => {
        if (controller.signal.aborted) return
        setProject(result)
      })
      .catch((err) => {
        if (controller.signal.aborted) return
        setError(getApiError(err))
      })
      .finally(() => {
        if (controller.signal.aborted) return
        setLoading(false)
      })

    return () => controller.abort()
  }, [projectId])

  const statusStyles = {
    ACTIVE: 'bg-success/10 text-success',
    INACTIVE: 'bg-warning/10 text-warning',
    ARCHIVED: 'bg-slate-500/10 text-slate-400',
  }

  return (
    <div className="fixed inset-0 z-50 flex items-center justify-center bg-black/70 p-4 backdrop-blur-sm">

      <section
        role="dialog"
        aria-modal="true"
        aria-labelledby="project-details-title"
        className="max-h-[90vh] w-full max-w-xl overflow-y-auto rounded-2xl border border-border bg-panel p-6 shadow-2xl"
      >

        <div className="flex items-center gap-3">

          <div className="rounded-xl bg-brand/15 p-3 text-brand-light">
            <FolderKanban size={26} />
          </div>

          <div className="flex-1">
            <h2
              id="project-details-title"
              className="text-xl font-semibold"
            >
              Project Details
            </h2>

            <p className="mt-1 text-xs text-text-secondary">
              Testing workspace information
            </p>
          </div>

          <button
            onClick={onClose}
            aria-label="Close project details"
            className="text-text-secondary hover:text-white"
          >
            <X size={23} />
          </button>

        </div>

        {loading && (
          <div className="flex flex-col items-center py-12">
            <LoaderCircle
              size={35}
              className="animate-spin text-brand-light"
            />

            <p className="mt-3 text-sm text-text-secondary">
              Loading project details...
            </p>
          </div>
        )}

        {error && (
          <div
            role="alert"
            className="mt-6 flex gap-2 rounded-xl border border-danger/30 bg-danger/5 p-4 text-sm text-danger"
          >
            <AlertCircle
              size={19}
              className="shrink-0"
            />

            {error}
          </div>
        )}

        {project && (
          <div className="mt-6 space-y-5">

            <div className="rounded-xl bg-sidebar p-5">

              <div className="flex flex-wrap items-center justify-between gap-3">

                <span className="text-xs text-text-secondary">
                  Project #{project.id}
                </span>

                <span
                  className={`rounded-full px-3 py-1 text-xs font-medium ${
                    statusStyles[project.status] ||
                    'text-text-secondary'
                  }`}
                >
                  {project.status}
                </span>

              </div>

              <h3 className="mt-3 break-words text-xl font-bold">
                {project.project_name}
              </h3>

            </div>

            <div>
              <p className="mb-2 text-sm font-medium">
                Description
              </p>

              <p className="whitespace-pre-wrap break-words rounded-xl bg-sidebar p-4 text-sm leading-relaxed text-text-secondary">
                {project.description ||
                  'No description provided.'}
              </p>
            </div>

            <div>
              <p className="mb-2 flex items-center gap-2 text-sm font-medium">
                <Globe size={17} />
                Website URL
              </p>

              <p className="break-all rounded-xl bg-sidebar p-4 text-sm text-brand-light">
                {project.website_url}
              </p>
            </div>

            <div className="grid grid-cols-1 gap-3 sm:grid-cols-2">

              <div className="rounded-xl bg-sidebar p-4">

                <p className="flex items-center gap-2 text-xs text-text-secondary">
                  <CalendarDays size={15} />
                  Created At
                </p>

                <p className="mt-2 text-sm">
                  {new Date(
                    project.created_at
                  ).toLocaleString('en-IN')}
                </p>

              </div>

              <div className="rounded-xl bg-sidebar p-4">

                <p className="flex items-center gap-2 text-xs text-text-secondary">
                  <Clock size={15} />
                  Last Updated
                </p>

                <p className="mt-2 text-sm">
                  {new Date(
                    project.updated_at
                  ).toLocaleString('en-IN')}
                </p>

              </div>

            </div>

          </div>
        )}

        <div className="mt-6 flex justify-end gap-3 border-t border-border pt-5">

          <button
            onClick={onClose}
            className="rounded-xl border border-border px-5 py-3 text-sm hover:bg-sidebar"
          >
            Close
          </button>

          {project && (
            <button
              onClick={() => onEdit(project)}
              className="flex items-center gap-2 rounded-xl bg-brand px-5 py-3 text-sm font-medium text-white hover:bg-brand-dark"
            >
              <Pencil size={17} />
              Edit Project
            </button>
          )}

        </div>

      </section>

    </div>
  )
}

export default ProjectDetails
