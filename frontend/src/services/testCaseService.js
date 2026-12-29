
import api from './api'

const testCaseService = {

  async getTestCases(filters = {}, signal) {

    const params = Object.fromEntries(
      Object.entries(filters).filter(
        ([, value]) =>
          value !== '' &&
          value !== null &&
          value !== undefined
      )
    )

    const response = await api.get('/test-cases', {
      params,
      signal,
    })

    return response.data

  },


  async getStatistics(filters = {}, signal) {

    const params = Object.fromEntries(
      Object.entries(filters).filter(
        ([, value]) =>
          value !== '' &&
          value !== null &&
          value !== undefined
      )
    )

    const response = await api.get('/test-cases/stats', {
      params,
      signal,
    })

    return response.data

  },


  async getTestCase(caseId, signal) {

    const response = await api.get(
      `/test-cases/${caseId}`,
      { signal }
    )

    return response.data

  },

}

export default testCaseService
