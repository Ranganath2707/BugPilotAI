
import {
  useState,
  useEffect,
  useCallback,
} from 'react'

import {
  dashboardService,
} from '../services/dashboardService'

import { getApiError } from '../services/api'

export function useDashboard() {
  const [data, setData] = useState(null)
  const [loading, setLoading] = useState(true)
  const [error, setError] = useState(null)
  const [lastUpdated, setLastUpdated] = useState(null)
  const [refreshKey, setRefreshKey] = useState(0)

  useEffect(() => {
    const controller = new AbortController()

    dashboardService
      .getStatistics(controller.signal)

      .then((result) => {
        if (controller.signal.aborted) return

        setData(result)
        setError(null)
        setLastUpdated(new Date())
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
    data,
    loading,
    error,
    lastUpdated,
    refresh,
  }
}
