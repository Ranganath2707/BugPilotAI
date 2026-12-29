
import { useState } from 'react'

import {
  Archive,
  X,
  AlertTriangle,
  LoaderCircle,
} from 'lucide-react'

import { getApiError } from '../../services/api'

function ArchiveDialog({
  project,
  onConfirm,
  onClose,
}) {
  const [submitting, setSubmitting] = useState(false)
  const [error, setError] = useState(null)

  async function handleArchive() {
    if (submitting) return

    setSubmitting(true)
    setError(null)

    try {
      await onConfirm(project.id)
    } catch (err) {
      setError(getApiError(err))
    } finally {
      setSubmitting(false)
    }
  }

  return (
    <div className="fixed inset-0 z-50 flex items-center justify-center bg-black/70 p-4 backdrop-blur-sm">

      <section
        role="alertdialog"
        aria-modal="true"
        aria-labelledby="archive-title"
        aria-describedby="archive-description"
        className="w-full max-w-md rounded-2xl border border-border bg-panel p-6 shadow-2xl"
      >

        <div className="flex items-start justify-between">

          <div className="rounded-xl bg-warning/15 p-3 text-warning">
            <Archive size={28} />
          </div>

          <button
            disabled={submitting}
            onClick={onClose}
            aria-label="Close archive confirmation"
            className="text-text-secondary hover:text-white"
          >
            <X size={22} />
          </button>

        </div>

        <h2
          id="archive-title"
          className="mt-5 text-xl font-semibold"
        >
          Archive Project?
        </h2>

        <p
          id="archive-description"
          className="mt-3 text-sm leading-relaxed text-text-secondary"
        >
          Are you sure you want to archive
          this testing workspace?
        </p>

        <div className="mt-4 break-words rounded-xl border border-border bg-sidebar p-4">

          <p className="font-medium">
            {project.project_name}
          </p>

          <p className="mt-1 text-xs text-text-secondary">
            Project #{project.id}
          </p>

        </div>

        <div className="mt-4 flex items-start gap-3 rounded-xl border border-warning/20 bg-warning/5 p-4">

          <AlertTriangle
            size={20}
            className="shrink-0 text-warning"
          />

          <p className="text-xs leading-relaxed text-text-secondary">
            Archived projects are unavailable for
            operations that require an active project.
            Existing records are retained.
          </p>

        </div>

        {error && (
          <p
            role="alert"
            className="mt-4 rounded-xl bg-danger/10 p-3 text-sm text-danger"
          >
            {error}
          </p>
        )}

        <div className="mt-6 flex justify-end gap-3">

          <button
            disabled={submitting}
            onClick={onClose}
            className="rounded-xl border border-border px-4 py-3 text-sm hover:bg-sidebar"
          >
            Cancel
          </button>

          <button
            disabled={submitting}
            onClick={handleArchive}
            className="flex items-center gap-2 rounded-xl bg-warning px-4 py-3 text-sm font-semibold text-black hover:opacity-90 disabled:opacity-50"
          >

            {submitting ? (
              <LoaderCircle
                size={17}
                className="animate-spin"
              />
            ) : (
              <Archive size={17} />
            )}

            {submitting
              ? 'Archiving...'
              : 'Archive Project'}

          </button>

        </div>

      </section>

    </div>
  )
}

export default ArchiveDialog
