
import {
  useState,
  useEffect,
  useCallback,
} from 'react'

import {
  projectService,
} from '../services/projectService'

import { getApiError } from '../services/api'

export function useProjects() {
  const [projects, setProjects] = useState([])
  const [loading, setLoading] = useState(true)
  const [error, setError] = useState(null)
  const [refreshKey, setRefreshKey] = useState(0)

  useEffect(() => {
    const controller = new AbortController()

    projectService
      .getProjects(controller.signal)

      .then((result) => {
        if (controller.signal.aborted) return

        setProjects(result)
        setError(null)
      })

      .catch((err) => {
        if (controller.signal.aborted) return

        setError(getApiError(err))
      })

      .finally(() => {
        if (controller.signal.aborted) return

        setLoading(false)
      })

    return () => {
      controller.abort()
    }
  }, [refreshKey])

  const refresh = useCallback(() => {
    setLoading(true)
    setError(null)

    setRefreshKey((previous) => previous + 1)
  }, [])

  return {
    projects,
    loading,
    error,
    refresh,
  }
}
