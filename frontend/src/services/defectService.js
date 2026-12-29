
import axios from "axios";

const BASE_URL = "/api/v1/defects";

function extractData(response) {
  if (!response.data?.success) {
    throw new Error(
      response.data?.message || "Defect operation failed."
    );
  }

  return response.data.data;
}

const defectService = {

  // Retrieve defects with filters

  async getDefects(filters = {}, signal) {
    const params = Object.fromEntries(
      Object.entries(filters).filter(
        ([, value]) =>
          value !== "" &&
          value !== null &&
          value !== undefined
      )
    );

    const response = await axios.get(BASE_URL, {
      params,
      signal,
      timeout: 30000,
    });

    return extractData(response);
  },

  // Defect statistics

  async getStatistics(projectId, signal) {
    const response = await axios.get(
      `${BASE_URL}/stats`,
      {
        params: projectId
          ? { project_id: projectId }
          : {},
        signal,
        timeout: 30000,
      }
    );

    return extractData(response);
  },

  // Individual defect details

  async getDefect(defectId, signal) {
    const response = await axios.get(
      `${BASE_URL}/${encodeURIComponent(defectId)}`,
      {
        signal,
        timeout: 30000,
      }
    );

    return extractData(response);
  },

  // Failure analysis

  async analyzeFailures(executionId) {
    const response = await axios.post(
      `${BASE_URL}/analyze`,
      {
        execution_id: executionId,
      },
      {
        timeout: 0,
      }
    );

    return extractData(response);
  },

  // Generate AI defect reports

  async generateDefects({
    analysisId,
    requirements = "",
    maxFailures = 10,
    allowAI = false,
  }) {

    if (!allowAI) {
      throw new Error(
        "Explicit AI permission is required."
      );
    }

    const response = await axios.post(
      `${BASE_URL}/generate`,
      {
        analysis_id: analysisId,
        requirements,
        max_failures: Number(maxFailures),
        allow_ai: allowAI,
      },
      {
        timeout: 0,
      }
    );

    return extractData(response);
  },

  // Severity and priority classification

  async classifyDefects(generationId) {
    const response = await axios.post(
      `${BASE_URL}/classify`,
      {
        generation_id: generationId,
      },
      {
        timeout: 0,
      }
    );

    return extractData(response);
  },

  // Screenshot evidence processing

  async manageEvidence(classificationId) {
    const response = await axios.post(
      `${BASE_URL}/evidence`,
      {
        classification_id: classificationId,
      },
      {
        timeout: 0,
      }
    );

    return extractData(response);
  },

  // Save defect reports to PostgreSQL

  async importDefects(projectId, evidenceReportId) {
    const response = await axios.post(
      `${BASE_URL}/import`,
      {
        project_id: Number(projectId),
        evidence_report_id: evidenceReportId,
      },
      {
        timeout: 30000,
      }
    );

    return extractData(response);
  },

  // Human review

  async reviewDefect(
    defectId,
    decision,
    reviewer,
    comments = ""
  ) {
    const response = await axios.post(
      `${BASE_URL}/${encodeURIComponent(defectId)}/review`,
      {
        decision,
        reviewer: reviewer.trim(),
        comments: comments.trim(),
      },
      {
        timeout: 30000,
      }
    );

    return extractData(response);
  },

  // Developer assignment

  async assignDefect(defectId, developer, changedBy) {
    const response = await axios.post(
      `${BASE_URL}/${encodeURIComponent(defectId)}/assign`,
      {
        developer: developer.trim(),
        changed_by: changedBy.trim(),
      },
      {
        timeout: 30000,
      }
    );

    return extractData(response);
  },

  // Defect life-cycle status update

  async updateStatus(
    defectId,
    newStatus,
    changedBy,
    comments = ""
  ) {
    const response = await axios.patch(
      `${BASE_URL}/${encodeURIComponent(defectId)}/status`,
      {
        new_status: newStatus,
        changed_by: changedBy.trim(),
        comments: comments.trim(),
      },
      {
        timeout: 30000,
      }
    );

    return extractData(response);
  },

  // Defect audit history

  async getHistory(defectId, signal) {
    const response = await axios.get(
      `${BASE_URL}/${encodeURIComponent(defectId)}/history`,
      {
        signal,
        timeout: 30000,
      }
    );

    return extractData(response);
  },

  // Intermediate report retrieval

  async getAnalysis(analysisId) {
    const response = await axios.get(
      `${BASE_URL}/analysis/${encodeURIComponent(analysisId)}`
    );

    return extractData(response);
  },

  async getGeneratedDefects(generationId) {
    const response = await axios.get(
      `${BASE_URL}/generated/${encodeURIComponent(generationId)}`
    );

    return extractData(response);
  },

  async getClassification(classificationId) {
    const response = await axios.get(
      `${BASE_URL}/classified/${encodeURIComponent(classificationId)}`
    );

    return extractData(response);
  },

  async getEvidence(evidenceReportId) {
    const response = await axios.get(
      `${BASE_URL}/evidence/${encodeURIComponent(evidenceReportId)}`
    );

    return extractData(response);
  },
};

export default defectService;
