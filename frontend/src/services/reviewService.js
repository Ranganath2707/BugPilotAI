
import api from './api'


function extractData(response) {

  const result = response.data

  if (result?.success !== true || !result.data) {

    throw new Error(
      result?.message || 'Review operation failed.'
    )

  }

  return result.data

}


const reviewService = {

  async getTestCases(generationId, signal) {

    const response = await api.get(
      `/review/test-cases/${encodeURIComponent(generationId)}`,
      { signal }
    )

    return extractData(response)

  },


  async submitReview(payload) {

    const response = await api.post(
      '/review/submit',
      payload
    )

    return extractData(response)

  },


  async exportApprovedCases(reviewId) {

    const response = await api.post(
      '/review/export',
      {
        review_id: reviewId,
      }
    )

    return extractData(response)

  },


  async correctTestCases(payload) {

    const response = await api.post(
      '/review/correct',
      payload
    )

    return extractData(response)

  },

}

export default reviewService
