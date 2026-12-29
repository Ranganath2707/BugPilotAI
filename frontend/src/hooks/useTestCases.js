
import {
  useState,
  useEffect,
  useRef,
  useCallback,
} from 'react'

import testCaseService from '../services/testCaseService'
import { getApiError } from '../services/api'


const INITIAL_FILTERS = {
  project_id: '',
  generation_id: '',
  search: '',
  priority: '',
  test_type: '',
  approval_status: '',
  automation_supported: '',
  page: 1,
  page_size: 10,
}


export function useTestCases() {

  const [filters, setFilters] =
    useState(INITIAL_FILTERS)

  const [result, setResult] =
    useState(null)

  const [statistics, setStatistics] =
    useState(null)

  const [selectedCase, setSelectedCase] =
    useState(null)

  const [loading, setLoading] =
    useState(true)

  const [statisticsLoading, setStatisticsLoading] =
    useState(true)

  const [detailLoading, setDetailLoading] =
    useState(false)

  const [error, setError] =
    useState(null)

  const [statisticsError, setStatisticsError] =
    useState(null)

  const [detailError, setDetailError] =
    useState(null)

  const [refreshKey, setRefreshKey] =
    useState(0)

  const detailController = useRef(null)

  const {
    project_id: projectId,
    generation_id: generationId,
  } = filters


  // Retrieve paginated test cases

  useEffect(() => {

    const controller = new AbortController()

    async function loadTestCases() {

      setLoading(true)
      setError(null)

      try {

        const data = await testCaseService.getTestCases(
          filters,
          controller.signal
        )

        if (!controller.signal.aborted) {

          setResult(data)

        }

      } catch (err) {

        if (!controller.signal.aborted) {

          setError(getApiError(err))
          setResult(null)

        }

      } finally {

        if (!controller.signal.aborted) {

          setLoading(false)

        }

      }

    }

    loadTestCases()

    return () => controller.abort()

  }, [filters, refreshKey])


  // Retrieve project and generation statistics

  useEffect(() => {

    const controller = new AbortController()

    async function loadStatistics() {

      setStatisticsLoading(true)
      setStatisticsError(null)

      try {

        const data = await testCaseService.getStatistics(
          {
            project_id: projectId,
            generation_id: generationId,
          },
          controller.signal
        )

        if (!controller.signal.aborted) {

          setStatistics(data)

        }

      } catch (err) {

        if (!controller.signal.aborted) {

          setStatisticsError(getApiError(err))
          setStatistics(null)

        }

      } finally {

        if (!controller.signal.aborted) {

          setStatisticsLoading(false)

        }

      }

    }

    loadStatistics()

    return () => controller.abort()

  }, [projectId, generationId, refreshKey])


  // Update search and filter settings

  const updateFilters = useCallback((changes) => {

    setFilters((previous) => ({
      ...previous,
      ...changes,
      page: 1,
    }))

  }, [])


  // Pagination

  const changePage = useCallback((page) => {

    if (!Number.isInteger(page) || page < 1) return

    setFilters((previous) => ({
      ...previous,
      page,
    }))

  }, [])


  // Reset filters

  const resetFilters = useCallback(() => {

    setFilters({
      ...INITIAL_FILTERS,
    })

  }, [])


  // Refresh database records

  const refresh = useCallback(() => {

    setRefreshKey((previous) => previous + 1)

  }, [])


  // Open individual test case details

  const openTestCase = useCallback(async (caseId) => {

    detailController.current?.abort()

    const controller = new AbortController()

    detailController.current = controller

    setSelectedCase(null)
    setDetailError(null)
    setDetailLoading(true)

    try {

      const data = await testCaseService.getTestCase(
        caseId,
        controller.signal
      )

      if (!controller.signal.aborted) {

        setSelectedCase(data)

      }

    } catch (err) {

      if (!controller.signal.aborted) {

        setDetailError(getApiError(err))

      }

    } finally {

      if (!controller.signal.aborted) {

        setDetailLoading(false)

      }

    }

  }, [])


  // Close test case details

  const closeTestCase = useCallback(() => {

    detailController.current?.abort()

    detailController.current = null

    setSelectedCase(null)
    setDetailError(null)
    setDetailLoading(false)

  }, [])


  // Cancel detail request during unmount

  useEffect(() => {

    return () => detailController.current?.abort()

  }, [])


  return {

    filters,

    result,

    testCases: result?.items || [],

    statistics,

    selectedCase,

    loading,

    statisticsLoading,

    detailLoading,

    error,

    statisticsError,

    detailError,

    updateFilters,

    changePage,

    resetFilters,

    refresh,

    openTestCase,

    closeTestCase,

  }

}
