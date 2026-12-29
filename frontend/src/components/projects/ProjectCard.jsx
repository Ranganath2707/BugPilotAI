
import {
  FolderKanban,
  Globe,
  CalendarDays,
  Eye,
  Pencil,
  Archive,
} from 'lucide-react'

import { motion } from 'motion/react'

const statusStyles = {
  ACTIVE: 'bg-success/10 text-success',
  INACTIVE: 'bg-warning/10 text-warning',
  ARCHIVED: 'bg-slate-500/10 text-slate-400',
}

function ProjectCard({
  project,
  onView,
  onEdit,
  onArchive,
}) {
  return (
    <motion.article
      initial={{ opacity: 0, y: 12 }}
      animate={{ opacity: 1, y: 0 }}
      whileHover={{ y: -3 }}
      className="flex min-w-0 flex-col rounded-2xl border border-border bg-panel p-5 transition-colors hover:border-brand/50"
    >
      <div className="flex items-start gap-3">

        <div className="rounded-xl bg-brand/15 p-3 text-brand-light">
          <FolderKanban size={24} />
        </div>

        <div className="min-w-0 flex-1">

          <h3 className="break-words text-lg font-semibold">
            {project.project_name}
          </h3>

          <p className="mt-1 text-xs text-text-secondary">
            Project #{project.id}
          </p>

        </div>

        <span
          className={`rounded-full px-3 py-1 text-xs font-medium ${
            statusStyles[project.status] ||
            'bg-sidebar text-text-secondary'
          }`}
        >
          {project.status}
        </span>

      </div>

      <p className="mt-5 min-h-12 break-words text-sm leading-relaxed text-text-secondary">
        {project.description ||
          'No description provided.'}
      </p>

      <div className="mt-4 flex items-center gap-2">

        <Globe
          size={16}
          className="shrink-0 text-brand-light"
        />

        <span
          title={project.website_url}
          className="truncate text-sm text-text-secondary"
        >
          {project.website_url}
        </span>

      </div>

      <div className="mt-3 flex items-center gap-2 text-xs text-text-secondary">

        <CalendarDays size={15} />

        Created:{' '}
        {new Date(
          project.created_at
        ).toLocaleDateString('en-IN')}

      </div>

      <div className="mt-auto pt-5">

        <div className="flex items-center justify-between border-t border-border pt-4">

          <button
            onClick={() => onView(project)}
            className="flex items-center gap-2 text-sm font-medium text-brand-light hover:text-white"
          >
            <Eye size={17} />
            View Details
          </button>

          <div className="flex items-center gap-2">

            <button
              title="Edit project"
              aria-label="Edit project"
              onClick={() => onEdit(project)}
              className="rounded-lg bg-sidebar p-2.5 text-text-secondary hover:text-brand-light"
            >
              <Pencil size={17} />
            </button>

            <button
              title="Archive project"
              aria-label="Archive project"
              disabled={project.status === 'ARCHIVED'}
              onClick={() => onArchive(project)}
              className="rounded-lg bg-sidebar p-2.5 text-text-secondary hover:text-danger disabled:opacity-30"
            >
              <Archive size={17} />
            </button>

          </div>

        </div>

      </div>

    </motion.article>
  )
}

export default ProjectCard
