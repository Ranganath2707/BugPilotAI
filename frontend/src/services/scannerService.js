
import api from './api'

export const scannerService = {
  async scanWebsite(payload) {
    const response = await api.post(
      '/scanner/scan',
      payload,
      {
        timeout: 120000,
      }
    )

    const result = response.data

    if (!result?.success || !result.scan_id) {
      throw new Error(
        result?.message || 'Website scanning failed.'
      )
    }

    return result
  },

  async getReports(signal) {
    const response = await api.get(
      '/scanner/reports',
      { signal }
    )

    const result = response.data

    if (
      !result?.success ||
      !Array.isArray(result.reports)
    ) {
      throw new Error(
        'Invalid scan history received from the server.'
      )
    }

    return result.reports
  },

  async getReport(scanId, signal) {
    const response = await api.get(
      `/scanner/reports/${encodeURIComponent(scanId)}`,
      { signal }
    )

    const result = response.data

    if (
      !result?.success ||
      !result.data?.website_data
    ) {
      throw new Error(
        'Invalid scan report received from the server.'
      )
    }

    return result.data
  },
}
