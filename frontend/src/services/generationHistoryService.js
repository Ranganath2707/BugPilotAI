
import api from './api'

const validateResponse = (response) => {
  const result = response.data

  if (
    result?.success !== true ||
    !result.data ||
    typeof result.data !== 'object'
  ) {
    throw new Error(
      result?.message || 'Invalid generation history response.'
    )
  }

  return result.data
}

export const generationHistoryService = {

  async getHistory(signal) {
    const response = await api.get(
      '/ai/history',
      { signal }
    )

    return validateResponse(response)
  },

  async getScenarios(generationId, signal) {
    const response = await api.get(
      `/ai/scenarios/${encodeURIComponent(generationId)}`,
      { signal }
    )

    return validateResponse(response)
  },

  async getTestData(generationId, signal) {
    const response = await api.get(
      `/ai/test-data/${encodeURIComponent(generationId)}`,
      { signal }
    )

    return validateResponse(response)
  },

  async getTestCases(generationId, signal) {
    const response = await api.get(
      `/ai/test-cases/${encodeURIComponent(generationId)}`,
      { signal }
    )

    return validateResponse(response)
  },

  async getCoverage(coverageId, signal) {
    const response = await api.get(
      `/ai/coverage/${encodeURIComponent(coverageId)}`,
      { signal }
    )

    return validateResponse(response)
  }

}

export default generationHistoryService
