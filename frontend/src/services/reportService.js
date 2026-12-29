
import axios from "axios";

const BASE_URL = "/api/v1/reports";

function extractData(response) {
  if (!response.data?.success) {
    throw new Error(
      response.data?.message || "Report operation failed."
    );
  }

  return response.data.data;
}

const reportService = {

  // Generate Excel testing report

  async generateExcelReport({
    scenarioGenerationId,
    testCaseGenerationId,
    executionId,
  }) {
    const response = await axios.post(
      `${BASE_URL}/excel`,
      {
        scenario_generation_id: scenarioGenerationId,
        test_case_generation_id: testCaseGenerationId,
        execution_id: executionId,
      },
      {
        timeout: 0,
      }
    );

    return extractData(response);
  },

  // Generate PDF testing report

  async generatePDFReport(executionId) {
    const response = await axios.post(
      `${BASE_URL}/pdf`,
      {
        execution_id: executionId,
      },
      {
        timeout: 0,
      }
    );

    return extractData(response);
  },

  // Generate requirements traceability matrix

  async generateRTMReport(executionIds) {
    const uniqueIds = [...new Set(executionIds)];

    if (!uniqueIds.length || uniqueIds.length > 20) {
      throw new Error(
        "Select between 1 and 20 execution reports."
      );
    }

    const response = await axios.post(
      `${BASE_URL}/rtm`,
      {
        execution_ids: uniqueIds,
      },
      {
        timeout: 0,
      }
    );

    return extractData(response);
  },

  // Build validated download URL

  getDownloadUrl(reportType, filename) {
    const allowedTypes = [
      "excel",
      "pdf",
      "rtm-excel",
      "rtm-json",
    ];

    if (!allowedTypes.includes(reportType)) {
      throw new Error("Unsupported report type.");
    }

    if (!filename || /[/\\]/.test(filename)) {
      throw new Error("Invalid report filename.");
    }

    return `${BASE_URL}/download/${reportType}/${encodeURIComponent(filename)}`;
  },

  // Download generated report

  async downloadReport(reportType, filename) {
    const url = this.getDownloadUrl(
      reportType,
      filename
    );

    const response = await axios.get(url, {
      responseType: "blob",
      timeout: 60000,
    });

    const blobUrl = URL.createObjectURL(response.data);

    try {
      const link = document.createElement("a");

      link.href = blobUrl;
      link.download = filename;

      document.body.appendChild(link);
      link.click();
      link.remove();

    } finally {
      setTimeout(
        () => URL.revokeObjectURL(blobUrl),
        1000
      );
    }
  },

  // Retrieve generated RTM JSON for dashboard preview

  async getRTMData(filename) {
    const response = await axios.get(
      this.getDownloadUrl("rtm-json", filename),
      {
        timeout: 30000,
      }
    );

    return response.data;
  },

  // Retrieve original test case generation

  async getTestCaseGeneration(generationId) {
    const response = await axios.get(
      `/api/v1/review/test-cases/${encodeURIComponent(generationId)}`,
      {
        timeout: 30000,
      }
    );

    return extractData(response);
  },
};

export default reportService;
