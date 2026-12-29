
import {
  useState,
  useEffect,
  useCallback,
  useRef
} from 'react'

import generationHistoryService from '../services/generationHistoryService'
import { getApiError } from '../services/api'

const getErrorMessage = (error) => {
  return error?.isAxiosError
    ? getApiError(error)
    : error?.message || 'Unable to retrieve generation history.'
}

export function useGenerationHistory() {

  const [history, setHistory] = useState(null)
  const [loading, setLoading] = useState(true)
  const [restoring, setRestoring] = useState(false)

  const [historyError, setHistoryError] = useState(null)
  const [restoreError, setRestoreError] = useState(null)

  const [refreshKey, setRefreshKey] = useState(0)

  const restoreController = useRef(null)
  const restoreLock = useRef(false)

  useEffect(() => {

    const controller = new AbortController()

    const loadHistory = async () => {

      try {

        const result =
          await generationHistoryService.getHistory(
            controller.signal
          )

        if (!controller.signal.aborted) {
          setHistory(result)
          setHistoryError(null)
        }

      } catch (error) {

        if (!controller.signal.aborted) {
          setHistoryError(getErrorMessage(error))
        }

      } finally {

        if (!controller.signal.aborted) {
          setLoading(false)
        }

      }
    }

    loadHistory()

    return () => controller.abort()

  }, [refreshKey])

  useEffect(() => {

    return () => {
      restoreController.current?.abort()
    }

  }, [])

  const refreshHistory = useCallback(() => {

    setLoading(true)
    setHistoryError(null)
    setRefreshKey((previous) => previous + 1)

  }, [])

  const restoreGeneration = useCallback(async ({
    scenarioGenerationId,
    testDataGenerationId = null,
    testCaseGenerationId = null,
    coverageId = null
  }) => {

    if (restoreLock.current) {
      return null
    }

    restoreLock.current = true

    const controller = new AbortController()

    restoreController.current = controller

    setRestoring(true)
    setRestoreError(null)

    try {

      if (!scenarioGenerationId) {
        throw new Error(
          'Select a scenario generation first.'
        )
      }

      const signal = controller.signal

      const [
        scenarios,
        testData,
        testCases,
        coverage
      ] = await Promise.all([

        generationHistoryService.getScenarios(
          scenarioGenerationId,
          signal
        ),

        testDataGenerationId
          ? generationHistoryService.getTestData(
              testDataGenerationId,
              signal
            )
          : Promise.resolve(null),

        testCaseGenerationId
          ? generationHistoryService.getTestCases(
              testCaseGenerationId,
              signal
            )
          : Promise.resolve(null),

        coverageId
          ? generationHistoryService.getCoverage(
              coverageId,
              signal
            )
          : Promise.resolve(null)

      ])

      if (
        scenarios.generation_id !== scenarioGenerationId ||
        !scenarios.source_scan_id ||
        !Array.isArray(scenarios.test_scenarios)
      ) {
        throw new Error('Invalid scenario report.')
      }

      const scanId = scenarios.source_scan_id

      if (testData && (
        testData.generation_id !== testDataGenerationId ||
        testData.source_scan_id !== scanId ||
        !Array.isArray(testData.fields)
      )) {
        throw new Error(
          'Test data does not match the selected scan.'
        )
      }

      if (testCases && (
        testCases.generation_id !== testCaseGenerationId ||
        testCases.source_scan_id !== scanId ||
        testCases.source_scenario_generation_id !==
          scenarioGenerationId ||
        !Array.isArray(testCases.test_cases)
      )) {
        throw new Error(
          'Test cases do not match the selected generation.'
        )
      }

      if (
        testCases?.source_test_data_generation_id &&
        testCases.source_test_data_generation_id !==
          testDataGenerationId
      ) {
        throw new Error(
          'Test cases reference a different test data report.'
        )
      }

      if (coverage && (
        !testCases ||
        coverage.coverage_id !== coverageId ||
        coverage.source_scenario_generation_id !==
          scenarioGenerationId ||
        coverage.source_test_case_generation_id !==
          testCaseGenerationId ||
        !coverage.summary ||
        !Array.isArray(coverage.covered_scenarios) ||
        !Array.isArray(coverage.uncovered_scenarios)
      )) {
        throw new Error(
          'Coverage report does not match the selected generation.'
        )
      }

      if (signal.aborted) {
        return null
      }

      return {
        scanId,
        scenarios,
        testData,
        testCases,
        coverage
      }

    } catch (error) {

      if (!controller.signal.aborted) {
        setRestoreError(getErrorMessage(error))
      }

      return null

    } finally {

      const wasAborted = controller.signal.aborted

      controller.abort()

      restoreLock.current = false
      restoreController.current = null

      if (!wasAborted) {
        setRestoring(false)
      }

    }

  }, [])

  const clearRestoreError = useCallback(() => {

    setRestoreError(null)

  }, [])

  return {
    history,
    loading,
    restoring,
    historyError,
    restoreError,
    refreshHistory,
    restoreGeneration,
    clearRestoreError
  }

}
