
import {
  useState,
  useRef,
  useEffect,
} from 'react'

import { aiService } from '../services/aiService'
import { getApiError } from '../services/api'


export function useAIGeneration() {

  // Generation states

  const [processedScan, setProcessedScan] =
    useState(null)

  const [scenarioResult, setScenarioResult] =
    useState(null)

  const [testDataResult, setTestDataResult] =
    useState(null)

  const [testCaseResult, setTestCaseResult] =
    useState(null)

  const [coverageResult, setCoverageResult] =
    useState(null)

  // Operation states

  const [activeOperation, setActiveOperation] =
    useState(null)

  const [error, setError] =
    useState(null)

  // Prevent duplicate operations

  const operationLock = useRef(false)

  const controllerRef = useRef(null)

  // Cancel active frontend request on unmount

  useEffect(() => {

    return () => {

      controllerRef.current?.abort()

    }

  }, [])


  // Common operation handler

  async function runOperation(
    operation,
    action
  ) {

    if (operationLock.current) {
      return null
    }

    operationLock.current = true

    const controller = new AbortController()

    controllerRef.current = controller

    setActiveOperation(operation)
    setError(null)

    try {

      const result = await action(
        controller.signal
      )

      if (controller.signal.aborted) {
        return null
      }

      return result

    } catch (err) {

      if (!controller.signal.aborted) {

        const message =
          err instanceof Error && !err.isAxiosError
            ? err.message
            : getApiError(err)

        setError(message)

      }

      return null

    } finally {

      operationLock.current = false

      if (!controller.signal.aborted) {

        setActiveOperation(null)

      }

      if (controllerRef.current === controller) {

        controllerRef.current = null

      }

    }

  }


  // Stage 1: Scan preprocessing

  async function preprocessScan(scanId) {

    return runOperation(
      'PREPROCESSING',

      async (signal) => {

        if (!scanId) {

          throw new Error(
            'Select a website scan first.'
          )

        }

        setProcessedScan(null)
        setScenarioResult(null)
        setTestDataResult(null)
        setTestCaseResult(null)
        setCoverageResult(null)

        const result =
          await aiService.preprocessScan(
            scanId,
            signal
          )

        if (
          result.source_scan_id !== scanId ||
          !Array.isArray(result.elements)
        ) {

          throw new Error(
            'Invalid scan preprocessing response.'
          )

        }

        if (!signal.aborted) {

          setProcessedScan(result)

        }

        return result

      }
    )

  }


  // Stage 2: AI scenario generation

  async function generateScenarios(payload) {

    return runOperation(
      'GENERATING_SCENARIOS',

      async (signal) => {

        if (
          processedScan?.source_scan_id !==
          payload.scan_id
        ) {

          throw new Error(
            'Preprocess the selected scan first.'
          )

        }

        if (!payload.allow_ai) {

          throw new Error(
            'AI processing permission is required.'
          )

        }

        setScenarioResult(null)
        setTestCaseResult(null)
        setCoverageResult(null)

        const result =
          await aiService.generateScenarios(
            payload,
            signal
          )

        if (
          !result.generation_id ||
          result.source_scan_id !== payload.scan_id ||
          !Array.isArray(result.test_scenarios)
        ) {

          throw new Error(
            'Invalid scenario generation response.'
          )

        }

        if (!signal.aborted) {

          setScenarioResult(result)

        }

        return result

      }
    )

  }


  // Stage 3: Intelligent test data generation

  async function generateTestData(scanId) {

    return runOperation(
      'GENERATING_TEST_DATA',

      async (signal) => {

        if (
          processedScan?.source_scan_id !== scanId
        ) {

          throw new Error(
            'Preprocess the selected scan first.'
          )

        }

        setTestDataResult(null)
        setTestCaseResult(null)
        setCoverageResult(null)

        const result =
          await aiService.generateTestData(
            scanId,
            signal
          )

        if (
          !result.generation_id ||
          result.source_scan_id !== scanId ||
          !Array.isArray(result.fields) ||
          !result.summary
        ) {

          throw new Error(
            'Invalid test data generation response.'
          )

        }

        if (!signal.aborted) {

          setTestDataResult(result)

        }

        return result

      }
    )

  }


  // Stage 4: AI test case generation

  async function generateTestCases(payload) {

    return runOperation(
      'GENERATING_TEST_CASES',

      async (signal) => {

        if (
          processedScan?.source_scan_id !==
          payload.scan_id
        ) {

          throw new Error(
            'Selected scan does not match processed data.'
          )

        }

        if (!scenarioResult?.generation_id) {

          throw new Error(
            'Generate test scenarios first.'
          )

        }

        if (
          scenarioResult.source_scan_id !==
          payload.scan_id
        ) {

          throw new Error(
            'Scenario report does not match the scan.'
          )

        }

        if (
          testDataResult &&
          testDataResult.source_scan_id !==
            payload.scan_id
        ) {

          throw new Error(
            'Test data does not match the scan.'
          )

        }

        if (!payload.allow_ai) {

          throw new Error(
            'AI processing permission is required.'
          )

        }

        setTestCaseResult(null)
        setCoverageResult(null)

        const requestPayload = {

          ...payload,

          scenario_generation_id:
            scenarioResult.generation_id,

          test_data_generation_id:
            testDataResult?.generation_id || null,

        }

        const result =
          await aiService.generateTestCases(
            requestPayload,
            signal
          )

        if (
          !result.generation_id ||
          result.source_scan_id !== payload.scan_id ||
          result.source_scenario_generation_id !==
            scenarioResult.generation_id ||
          !Array.isArray(result.test_cases)
        ) {

          throw new Error(
            'Invalid test case generation response.'
          )

        }

        if (!signal.aborted) {

          setTestCaseResult(result)

        }

        return result

      }
    )

  }


  // Stage 5: Coverage analysis

  async function analyzeCoverage() {

    return runOperation(
      'ANALYZING_COVERAGE',

      async (signal) => {

        if (!scenarioResult?.generation_id) {

          throw new Error(
            'Generate test scenarios first.'
          )

        }

        if (!testCaseResult?.generation_id) {

          throw new Error(
            'Generate test cases first.'
          )

        }

        if (
          testCaseResult.source_scenario_generation_id !==
          scenarioResult.generation_id
        ) {

          throw new Error(
            'Test cases do not match the selected scenario generation.'
          )

        }

        if (
          testCaseResult.source_scan_id !==
          scenarioResult.source_scan_id
        ) {

          throw new Error(
            'Scenario and test case reports belong to different scans.'
          )

        }

        setCoverageResult(null)

        const result =
          await aiService.analyzeCoverage(

            scenarioResult.generation_id,

            testCaseResult.generation_id,

            signal

          )

        if (
          !result.coverage_id ||
          !result.summary ||
          !Array.isArray(result.covered_scenarios) ||
          !Array.isArray(result.uncovered_scenarios) ||
          result.source_scenario_generation_id !==
            scenarioResult.generation_id ||
          result.source_test_case_generation_id !==
            testCaseResult.generation_id
        ) {

          throw new Error(
            'Invalid coverage analysis response.'
          )

        }

        if (!signal.aborted) {

          setCoverageResult(result)

        }

        return result

      }
    )

  }


  // Restore previously generated workspace

  async function restoreWorkspace(workspace) {

    return runOperation(
      'RESTORING_WORKSPACE',

      async (signal) => {

        const {
          scanId,
          scenarios,
          testData,
          testCases,
          coverage
        } = workspace

        if (
          !scanId ||
          !scenarios?.generation_id ||
          scenarios.source_scan_id !== scanId ||
          !Array.isArray(scenarios.test_scenarios)
        ) {
          throw new Error(
            'Invalid saved scenario generation.'
          )
        }

        if (testData && (
          testData.source_scan_id !== scanId ||
          !testData.generation_id ||
          !testData.summary ||
          !Array.isArray(testData.fields)
        )) {
          throw new Error(
            'Saved test data does not match the scan.'
          )
        }

        if (testCases && (
          testCases.source_scan_id !== scanId ||
          !testCases.generation_id ||
          testCases.source_scenario_generation_id !==
            scenarios.generation_id ||
          !Array.isArray(testCases.test_cases)
        )) {
          throw new Error(
            'Saved test cases do not match the scenarios.'
          )
        }

        if (
          testCases?.source_test_data_generation_id &&
          testCases.source_test_data_generation_id !==
            testData?.generation_id
        ) {
          throw new Error(
            'Saved test cases reference different test data.'
          )
        }

        if (coverage && (
          !testCases ||
          !coverage.coverage_id ||
          !coverage.summary ||
          !Array.isArray(coverage.covered_scenarios) ||
          !Array.isArray(coverage.uncovered_scenarios) ||
          coverage.source_scenario_generation_id !==
            scenarios.generation_id ||
          coverage.source_test_case_generation_id !==
            testCases.generation_id
        )) {
          throw new Error(
            'Saved coverage report does not match the workspace.'
          )
        }

        const restoredScan =
          await aiService.preprocessScan(
            scanId,
            signal
          )

        if (
          restoredScan.source_scan_id !== scanId ||
          !Array.isArray(restoredScan.elements)
        ) {
          throw new Error(
            'Unable to restore the original website scan.'
          )
        }

        if (signal.aborted) {
          return null
        }

        setProcessedScan(restoredScan)
        setScenarioResult(scenarios)
        setTestDataResult(testData || null)
        setTestCaseResult(testCases || null)
        setCoverageResult(coverage || null)

        return {
          scanId,
          processedScan: restoredScan,
          scenarios,
          testData,
          testCases,
          coverage
        }

      }
    )

  }


  // Reset generated results while preserving scan

  function resetGeneratedResults() {

    if (operationLock.current) {
      return false
    }

    setScenarioResult(null)
    setTestDataResult(null)
    setTestCaseResult(null)
    setCoverageResult(null)
    setError(null)

    return true

  }


  // Reset complete generation workflow

  function resetGeneration() {

    if (operationLock.current) {
      return false
    }

    setProcessedScan(null)
    setScenarioResult(null)
    setTestDataResult(null)
    setTestCaseResult(null)
    setCoverageResult(null)
    setError(null)
    setActiveOperation(null)

    return true

  }


  // Clear current error

  function clearError() {

    setError(null)

  }


  // Public hook interface

  return {

    processedScan,
    scenarioResult,
    testDataResult,
    testCaseResult,
    coverageResult,

    activeOperation,
    error,

    busy: activeOperation !== null,

    preprocessScan,
    generateScenarios,
    generateTestData,
    generateTestCases,
    analyzeCoverage,
    restoreWorkspace,
    resetGeneratedResults,
    resetGeneration,
    clearError,

  }

}
