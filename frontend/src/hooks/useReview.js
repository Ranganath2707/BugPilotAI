
import { useState, useRef, useEffect } from 'react'

import reviewService from '../services/reviewService'
import testCaseService from '../services/testCaseService'
import { getApiError } from '../services/api'


export function useReview() {

  const [report, setReport] = useState(null)
  const [decisions, setDecisions] = useState({})
  const [reviewResult, setReviewResult] = useState(null)
  const [exportResult, setExportResult] = useState(null)
  const [activeOperation, setActiveOperation] = useState(null)
  const [error, setError] = useState(null)

  const operationLock = useRef(false)

  const busy = activeOperation !== null


  async function runOperation(operation, callback) {

    if (operationLock.current) return null

    operationLock.current = true

    setActiveOperation(operation)
    setError(null)

    try {

      return await callback()

    } catch (err) {

      setError(
        err instanceof Error && !err.response
          ? err.message
          : getApiError(err)
      )

      return null

    } finally {

      operationLock.current = false

      setActiveOperation(null)

    }

  }


  async function loadGeneration(projectId, generationId) {

    return runOperation('LOADING', async () => {

      setReport(null)
      setDecisions({})
      setReviewResult(null)
      setExportResult(null)

      const [data, databaseResult] = await Promise.all([

        reviewService.getTestCases(generationId),

        testCaseService.getTestCases({
          project_id: projectId,
          generation_id: generationId,
          page_size: 100,
        }),

      ])

      if (
        data.generation_id !== generationId ||
        !Array.isArray(data.test_cases) ||
        data.test_cases.length === 0
      ) {

        throw new Error('Invalid generation report.')

      }

      const databaseCases = databaseResult.items || []

      if (
        databaseResult.total !== data.test_cases.length ||
        databaseCases.length !== data.test_cases.length
      ) {

        throw new Error(
          'This generation is not fully associated with the selected project in PostgreSQL.'
        )

      }

      const databaseMap = new Map(
        databaseCases.map((item) => [
          item.test_case_id,
          item,
        ])
      )

      const initialDecisions = {}

      for (const testCase of data.test_cases) {

        const savedCase = databaseMap.get(
          testCase.test_case_id
        )

        if (
          !savedCase ||
          String(savedCase.project_id) !== String(projectId)
        ) {

          throw new Error(
            'Test case project relationship mismatch.'
          )

        }

        initialDecisions[testCase.test_case_id] = {
          decision: savedCase.approval_status,
          comments: '',
        }

      }

      setReport(data)
      setDecisions(initialDecisions)

      return data

    })

  }


  function updateDecision(caseId, changes) {

    if (busy) return

    setDecisions((previous) => ({

      ...previous,

      [caseId]: {
        ...previous[caseId],
        ...changes,
      },

    }))

    setReviewResult(null)
    setExportResult(null)

  }


  async function submitReview(projectId, reviewer) {

    if (!report) return null

    return runOperation('SUBMITTING', async () => {

      if (!reviewer.trim()) {

        throw new Error('Reviewer name is required.')

      }

      const payload = {

        project_id: Number(projectId),

        generation_id: report.generation_id,

        reviewer: reviewer.trim(),

        decisions: report.test_cases.map((testCase) => ({

          test_case_id: testCase.test_case_id,

          decision:
            decisions[testCase.test_case_id]?.decision ||
            'PENDING',

          comments:
            decisions[testCase.test_case_id]?.comments ||
            '',

        })),

      }

      const result = await reviewService.submitReview(
        payload
      )

      if (
        !result.review_id ||
        result.database?.status !== 'SYNCHRONIZED'
      ) {

        throw new Error(
          'Review database synchronization could not be verified.'
        )

      }

      setReviewResult(result)
      setExportResult(null)

      return result

    })

  }


  async function exportApprovedCases() {

    if (!reviewResult?.review_id) return null

    return runOperation('EXPORTING', async () => {

      const result =
        await reviewService.exportApprovedCases(
          reviewResult.review_id
        )

      setExportResult(result)

      return result

    })

  }


  function resetReview() {

    if (busy) return

    setReport(null)
    setDecisions({})
    setReviewResult(null)
    setExportResult(null)
    setError(null)

  }


  useEffect(() => {

    return () => {
      operationLock.current = false
    }

  }, [])


  return {

    report,
    decisions,
    reviewResult,
    exportResult,
    activeOperation,
    busy,
    error,

    loadGeneration,
    updateDecision,
    submitReview,
    exportApprovedCases,
    resetReview,

  }

}
