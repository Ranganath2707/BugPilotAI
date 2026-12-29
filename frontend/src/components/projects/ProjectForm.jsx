
import { useState } from 'react'

import {
  FolderPlus,
  Pencil,
  X,
  Globe,
  LoaderCircle,
  AlertCircle,
} from 'lucide-react'

import { getApiError } from '../../services/api'

function ProjectForm({
  project = null,
  onSubmit,
  onClose,
}) {
  const isEdit = Boolean(project)

  const [form, setForm] = useState({
    project_name: project?.project_name || '',
    website_url: project?.website_url || '',
    description: project?.description || '',
    status: project?.status || 'ACTIVE',
  })

  const [errors, setErrors] = useState({})
  const [submitting, setSubmitting] = useState(false)
  const [submitError, setSubmitError] = useState(null)

  function updateField(field, value) {
    setForm((previous) => ({
      ...previous,
      [field]: value,
    }))

    setErrors((previous) => ({
      ...previous,
      [field]: undefined,
    }))

    setSubmitError(null)
  }

  function validate() {
    const validationErrors = {}

    if (!isEdit) {
      const name = form.project_name.trim()

      if (name.length < 3 || name.length > 150) {
        validationErrors.project_name =
          'Project name must contain 3 to 150 characters.'
      }

      try {
        const url = new URL(
          form.website_url.trim()
        )

        if (
          !['http:', 'https:'].includes(url.protocol)
        ) {
          throw new Error('Invalid protocol')
        }
      } catch {
        validationErrors.website_url =
          'Enter a valid HTTP or HTTPS URL.'
      }
    }

    setErrors(validationErrors)

    return Object.keys(validationErrors).length === 0
  }

  async function handleSubmit(event) {
    event.preventDefault()

    if (submitting || !validate()) return

    setSubmitting(true)
    setSubmitError(null)

    const payload = isEdit
      ? {
          description: form.description.trim(),
          status: form.status,
        }
      : {
          project_name: form.project_name.trim(),
          website_url: form.website_url.trim(),
          description:
            form.description.trim() || null,
        }

    try {
      await onSubmit(payload)
    } catch (error) {
      setSubmitError(getApiError(error))
    } finally {
      setSubmitting(false)
    }
  }

  const inputClass =
    'w-full rounded-xl border border-border bg-sidebar px-4 py-3 text-sm outline-none focus:border-brand disabled:opacity-60'

  return (
    <div className="fixed inset-0 z-50 flex items-center justify-center bg-black/70 p-4 backdrop-blur-sm">

      <section
        role="dialog"
        aria-modal="true"
        aria-labelledby="project-form-title"
        className="max-h-[90vh] w-full max-w-xl overflow-y-auto rounded-2xl border border-border bg-panel p-6 shadow-2xl"
      >

        <div className="flex items-center gap-3">

          <div className="rounded-xl bg-brand/15 p-3 text-brand-light">

            {isEdit ? (
              <Pencil size={24} />
            ) : (
              <FolderPlus size={24} />
            )}

          </div>

          <div className="flex-1">

            <h2
              id="project-form-title"
              className="text-xl font-semibold"
            >
              {isEdit
                ? 'Edit Project'
                : 'Create New Project'}
            </h2>

            <p className="mt-1 text-xs text-text-secondary">
              {isEdit
                ? 'Update your testing workspace.'
                : 'Set up a new software testing workspace.'}
            </p>

          </div>

          <button
            type="button"
            aria-label="Close form"
            disabled={submitting}
            onClick={onClose}
            className="text-text-secondary hover:text-white"
          >
            <X size={23} />
          </button>

        </div>

        <form
          onSubmit={handleSubmit}
          className="mt-6 space-y-5"
          noValidate
        >

          <div>

            <label
              htmlFor="project-name"
              className="mb-2 block text-sm font-medium"
            >
              Project Name *
            </label>

            <input
              id="project-name"
              type="text"
              value={form.project_name}
              disabled={isEdit || submitting}
              maxLength={150}
              onChange={(event) =>
                updateField(
                  'project_name',
                  event.target.value
                )
              }
              placeholder="Enter project name"
              className={inputClass}
            />

            {errors.project_name && (
              <p className="mt-2 text-xs text-danger">
                {errors.project_name}
              </p>
            )}

          </div>

          <div>

            <label
              htmlFor="website-url"
              className="mb-2 flex items-center gap-2 text-sm font-medium"
            >
              <Globe size={15} />
              Website URL *
            </label>

            <input
              id="website-url"
              type="url"
              value={form.website_url}
              disabled={isEdit || submitting}
              onChange={(event) =>
                updateField(
                  'website_url',
                  event.target.value
                )
              }
              placeholder="https://example.com"
              className={inputClass}
            />

            {errors.website_url && (
              <p className="mt-2 text-xs text-danger">
                {errors.website_url}
              </p>
            )}

          </div>

          {isEdit && (
            <p className="rounded-lg bg-sidebar p-3 text-xs text-text-secondary">
              Project name and website URL cannot be
              changed through the current API.
            </p>
          )}

          <div>

            <label
              htmlFor="project-description"
              className="mb-2 block text-sm font-medium"
            >
              Description
            </label>

            <textarea
              id="project-description"
              rows={4}
              value={form.description}
              disabled={submitting}
              onChange={(event) =>
                updateField(
                  'description',
                  event.target.value
                )
              }
              placeholder="Describe your testing objectives..."
              className={inputClass}
            />

          </div>

          {isEdit && (
            <div>

              <label
                htmlFor="project-status"
                className="mb-2 block text-sm font-medium"
              >
                Project Status
              </label>

              <select
                id="project-status"
                value={form.status}
                disabled={submitting}
                onChange={(event) =>
                  updateField(
                    'status',
                    event.target.value
                  )
                }
                className={inputClass}
              >
                <option value="ACTIVE">
                  Active
                </option>

                <option value="INACTIVE">
                  Inactive
                </option>

                <option value="ARCHIVED">
                  Archived
                </option>
              </select>

            </div>
          )}

          {submitError && (
            <div
              role="alert"
              className="flex items-start gap-2 rounded-xl border border-danger/30 bg-danger/5 p-3 text-sm text-danger"
            >
              <AlertCircle
                size={18}
                className="shrink-0"
              />

              {submitError}
            </div>
          )}

          <div className="flex justify-end gap-3 border-t border-border pt-5">

            <button
              type="button"
              disabled={submitting}
              onClick={onClose}
              className="rounded-xl border border-border px-5 py-3 text-sm hover:bg-sidebar"
            >
              Cancel
            </button>

            <button
              type="submit"
              disabled={submitting}
              className="flex items-center gap-2 rounded-xl bg-brand px-5 py-3 text-sm font-medium text-white hover:bg-brand-dark disabled:opacity-60"
            >

              {submitting && (
                <LoaderCircle
                  size={18}
                  className="animate-spin"
                />
              )}

              {submitting
                ? 'Saving...'
                : isEdit
                  ? 'Save Changes'
                  : 'Create Project'}

            </button>

          </div>

        </form>

      </section>

    </div>
  )
}

export default ProjectForm
