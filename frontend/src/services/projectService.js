
import api from './api'

export const projectService = {
  async getProjects(signal) {
    const response = await api.get('/projects', {
      signal,
    })

    const result = response.data

    if (Array.isArray(result)) {
      return result
    }

    if (Array.isArray(result?.value)) {
      return result.value
    }

    throw new Error(
      'Invalid project list received from the server.'
    )
  },

  async getProject(projectId, signal) {
    const response = await api.get(
      `/projects/${projectId}`,
      { signal }
    )

    return response.data
  },

  async createProject(projectData) {
    const response = await api.post(
      '/projects',
      projectData
    )

    return response.data
  },

  async updateProject(projectId, projectData) {
    const response = await api.patch(
      `/projects/${projectId}`,
      projectData
    )

    return response.data
  },

  async archiveProject(projectId) {
    const response = await api.patch(
      `/projects/${projectId}/archive`
    )

    return response.data
  },
}
