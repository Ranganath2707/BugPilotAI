
import { useState } from 'react'

import {
  FolderKanban,
  Plus,
  Activity,
  Archive,
  PauseCircle,
  RefreshCw,
  LoaderCircle,
  AlertCircle,
  Search,
} from 'lucide-react'

import { toast } from 'sonner'

import { useProjects } from '../hooks/useProjects'
import { projectService } from '../services/projectService'

import MetricCard from '../components/dashboard/MetricCard'

import ProjectCard from '../components/projects/ProjectCard'
import ProjectFilters from '../components/projects/ProjectFilters'
import ProjectForm from '../components/projects/ProjectForm'
import ProjectDetails from '../components/projects/ProjectDetails'
import ArchiveDialog from '../components/projects/ArchiveDialog'

function Projects() {
  const {
    projects,
    loading,
    error,
    refresh,
  } = useProjects()

  const [search, setSearch] = useState('')
  const [status, setStatus] = useState('ALL')

  const [modal, setModal] = useState(null)

  function closeModal() {
    setModal(null)
  }

  const activeCount = projects.filter(
    (project) => project.status === 'ACTIVE'
  ).length

  const inactiveCount = projects.filter(
    (project) => project.status === 'INACTIVE'
  ).length

  const archivedCount = projects.filter(
    (project) => project.status === 'ARCHIVED'
  ).length

  const filteredProjects = projects.filter(
    (project) => {
      const searchText = search.trim().toLowerCase()

      const matchesSearch = [
        project.project_name,
        project.description || '',
        project.website_url,
        String(project.id),
      ].some((value) =>
        value.toLowerCase().includes(searchText)
      )

      const matchesStatus =
        status === 'ALL' ||
        project.status === status

      return matchesSearch && matchesStatus
    }
  )

  async function handleCreate(payload) {
    await projectService.createProject(payload)

    toast.success('Project created successfully.')

    closeModal()
    refresh()
  }

  async function handleUpdate(payload) {
    await projectService.updateProject(
      modal.project.id,
      payload
    )

    toast.success('Project updated successfully.')

    closeModal()
    refresh()
  }

  async function handleArchive(projectId) {
    await projectService.archiveProject(projectId)

    toast.success('Project archived successfully.')

    closeModal()
    refresh()
  }

  const metrics = [
    {
      title: 'Total Projects',
      value: projects.length,
      description: 'All testing workspaces',
      icon: FolderKanban,
      color: '#c084fc',
    },
    {
      title: 'Active Projects',
      value: activeCount,
      description: 'Available for testing',
      icon: Activity,
      color: '#22c55e',
    },
    {
      title: 'Inactive Projects',
      value: inactiveCount,
      description: 'Temporarily inactive',
      icon: PauseCircle,
      color: '#f59e0b',
    },
    {
      title: 'Archived Projects',
      value: archivedCount,
      description: 'Retained project records',
      icon: Archive,
      color: '#94a3b8',
    },
  ]

  return (
    <div className="space-y-6">

      {/* Page heading */}

      <div className="flex flex-wrap items-center justify-between gap-4">

        <div>
          <h1 className="text-3xl font-bold tracking-tight">
            Projects
          </h1>

          <p className="mt-2 text-text-secondary">
            Create and manage your software testing workspaces.
          </p>
        </div>

        <div className="flex items-center gap-3">

          <button
            onClick={refresh}
            disabled={loading}
            aria-label="Refresh projects"
            title="Refresh projects"
            className="rounded-xl border border-border bg-panel p-3 text-text-secondary hover:text-brand-light"
          >
            <RefreshCw
              size={19}
              className={loading ? 'animate-spin' : ''}
            />
          </button>

          <button
            onClick={() => setModal({ type: 'create' })}
            className="flex items-center gap-2 rounded-xl bg-brand px-5 py-3 text-sm font-medium text-white hover:bg-brand-dark"
          >
            <Plus size={20} />
            New Project
          </button>

        </div>

      </div>

      {/* Project statistics */}

      <div className="grid grid-cols-1 gap-4 sm:grid-cols-2 xl:grid-cols-4">

        {metrics.map((metric, index) => (
          <MetricCard
            key={metric.title}
            {...metric}
            value={
              (loading || error) && !projects.length
                ? '—'
                : metric.value
            }
            index={index}
          />
        ))}

      </div>

      {/* Search and filtering */}

      <ProjectFilters
        search={search}
        status={status}
        onSearchChange={setSearch}
        onStatusChange={setStatus}
        resultCount={filteredProjects.length}
      />

      {/* Error state */}

      {error && (
        <div
          role="alert"
          className="flex flex-wrap items-center justify-between gap-3 rounded-xl border border-danger/30 bg-danger/5 p-4"
        >

          <div className="flex items-center gap-3 text-sm text-danger">
            <AlertCircle size={21} />

            <span>
              {error}
              {projects.length > 0 &&
                ' — showing previously loaded records.'}
            </span>
          </div>

          <button
            onClick={refresh}
            className="rounded-lg border border-danger/30 px-4 py-2 text-sm text-danger"
          >
            Try Again
          </button>

        </div>
      )}

      {/* Loading state */}

      {loading && !projects.length && (
        <div className="flex min-h-64 flex-col items-center justify-center">

          <LoaderCircle
            size={40}
            className="animate-spin text-brand-light"
          />

          <p className="mt-4 text-sm text-text-secondary">
            Loading projects...
          </p>

        </div>
      )}

      {/* Project cards */}

      {filteredProjects.length > 0 && (
        <div className="grid grid-cols-1 gap-5 lg:grid-cols-2 2xl:grid-cols-3">

          {filteredProjects.map((project) => (
            <ProjectCard
              key={project.id}
              project={project}
              onView={(selected) =>
                setModal({
                  type: 'view',
                  project: selected,
                })
              }
              onEdit={(selected) =>
                setModal({
                  type: 'edit',
                  project: selected,
                })
              }
              onArchive={(selected) =>
                setModal({
                  type: 'archive',
                  project: selected,
                })
              }
            />
          ))}

        </div>
      )}

      {/* Empty state */}

      {!loading &&
        !error &&
        filteredProjects.length === 0 && (
          <div className="rounded-2xl border border-border bg-panel p-12 text-center">

            {projects.length === 0 ? (
              <FolderKanban
                size={48}
                className="mx-auto text-brand-light"
              />
            ) : (
              <Search
                size={48}
                className="mx-auto text-text-secondary"
              />
            )}

            <h2 className="mt-5 text-xl font-semibold">
              {projects.length === 0
                ? 'No Projects Yet'
                : 'No Matching Projects'}
            </h2>

            <p className="mt-2 text-sm text-text-secondary">
              {projects.length === 0
                ? 'Create your first software testing workspace.'
                : 'Try changing your search or status filters.'}
            </p>

            <button
              onClick={() => {
                if (projects.length === 0) {
                  setModal({ type: 'create' })
                } else {
                  setSearch('')
                  setStatus('ALL')
                }
              }}
              className="mt-5 rounded-xl bg-brand px-5 py-3 text-sm font-medium text-white"
            >
              {projects.length === 0
                ? 'Create Project'
                : 'Clear Filters'}
            </button>

          </div>
        )}

      {/* Create project modal */}

      {modal?.type === 'create' && (
        <ProjectForm
          onSubmit={handleCreate}
          onClose={closeModal}
        />
      )}

      {/* Edit project modal */}

      {modal?.type === 'edit' && (
        <ProjectForm
          key={modal.project.id}
          project={modal.project}
          onSubmit={handleUpdate}
          onClose={closeModal}
        />
      )}

      {/* Project details modal */}

      {modal?.type === 'view' && (
        <ProjectDetails
          key={modal.project.id}
          projectId={modal.project.id}
          onClose={closeModal}
          onEdit={(project) =>
            setModal({
              type: 'edit',
              project,
            })
          }
        />
      )}

      {/* Archive confirmation modal */}

      {modal?.type === 'archive' && (
        <ArchiveDialog
          project={modal.project}
          onConfirm={handleArchive}
          onClose={closeModal}
        />
      )}

    </div>
  )
}

export default Projects
