
import axios from 'axios'

const api = axios.create({
  baseURL: '/api/v1',
  timeout: 30000,

  headers: {
    Accept: 'application/json',
    'Content-Type': 'application/json',
  },
})

api.interceptors.response.use(
  (response) => response,

  (error) => {
    if (!error.response) {
      console.error(
        'Backend connection failed:',
        error.message
      )
    }

    return Promise.reject(error)
  }
)

export function getApiError(error) {
  if (error.code === 'ECONNABORTED') {
    return 'Request timed out. Please try again.'
  }

  if (!error.response) {
    return 'Unable to connect to the BugPilot AI backend.'
  }

  const detail = error.response.data?.detail

  if (typeof detail === 'string') {
    return detail
  }

  if (Array.isArray(detail)) {
    return detail
      .map((item) => item.msg)
      .join(', ')
  }

  return `Request failed (${error.response.status}).`
}

export default api
