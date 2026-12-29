
import api from './api'

const AI_TIMEOUT = 180000

function validateResponse(response) {

  const result = response.data

  if (
    result?.success !== true ||
    !result.data ||
    typeof result.data !== 'object'
  ) {

    throw new Error(
      result?.message ||
      'Invalid AI API response.'
    )

  }

  return result.data

}

export const aiService = {

  async preprocessScan(scanId, signal) {

    const response = await api.post(
      '/ai/preprocess',
      {
        scan_id: scanId,
      },
      {
        signal,
      }
    )

    return validateResponse(response)

  },

  async generateScenarios(payload, signal) {

    const response = await api.post(
      '/ai/scenarios',
      payload,
      {
        timeout: AI_TIMEOUT,
        signal,
      }
    )

    return validateResponse(response)

  },

  async generateTestData(scanId, signal) {

    const response = await api.post(
      '/ai/test-data',
      {
        scan_id: scanId,
      },
      {
        signal,
      }
    )

    return validateResponse(response)

  },

  async generateTestCases(payload, signal) {

    const response = await api.post(
      '/ai/test-cases',
      payload,
      {
        timeout: AI_TIMEOUT,
        signal,
      }
    )

    return validateResponse(response)

  },

  async analyzeCoverage(
    scenarioGenerationId,
    testCaseGenerationId,
    signal
  ) {

    const response = await api.post(
      '/ai/coverage',
      {
        scenario_generation_id:
          scenarioGenerationId,

        test_case_generation_id:
          testCaseGenerationId,
      },
      {
        signal,
      }
    )

    return validateResponse(response)

  },

}
