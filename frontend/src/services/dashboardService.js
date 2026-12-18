
import api from './api'

export const dashboardService = {
  async getStatistics(signal) {
    const response = await api.get(
      '/dashboard/stats',
      { signal }
    )

    const result = response.data

    if (
      !result?.success ||
      !result?.data?.projects ||
      !result?.data?.executions ||
      !result?.data?.test_cases ||
      !result?.data?.defects
    ) {
      throw new Error(
        'Invalid dashboard response received.'
      )
    }

    return result.data
  },
}
