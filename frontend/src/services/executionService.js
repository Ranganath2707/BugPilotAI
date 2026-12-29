
import axios from "axios";

const BASE_URL = "/api/v1/execution";

function extractData(response) {
  if (!response.data?.success) {
    throw new Error(
      response.data?.message || "Execution operation failed."
    );
  }

  return response.data.data;
}

const executionService = {

  async getApprovedReports(projectId, signal) {
    const response = await axios.get(
      `${BASE_URL}/approved-reports`,
      {
        params: {
          project_id: projectId,
        },
        signal,
        timeout: 30000,
      }
    );

    return extractData(response);
  },

  async runTests(projectId, reviewId, headless = true) {
    const response = await axios.post(
      `${BASE_URL}/run`,
      {
        project_id: Number(projectId),
        review_id: reviewId,
        headless,
      },
      {
        timeout: 0,
      }
    );

    return extractData(response);
  },

  async getExecutionReports(signal) {
    const response = await axios.get(
      `${BASE_URL}/reports`,
      {
        signal,
        timeout: 30000,
      }
    );

    return extractData(response);
  },

  async getExecutionReport(executionId, signal) {
    const response = await axios.get(
      `${BASE_URL}/reports/${encodeURIComponent(executionId)}`,
      {
        signal,
        timeout: 30000,
      }
    );

    return extractData(response);
  },

  getScreenshotUrl(executionId, resultIndex) {
    return `${BASE_URL}/reports/${encodeURIComponent(executionId)}/screenshots/${resultIndex}`;
  },
};

export default executionService;
