
import { useCallback, useRef, useState } from "react";
import executionService from "../services/executionService";

function getErrorMessage(error) {
  const detail = error.response?.data?.detail;

  if (typeof detail === "string") {
    return detail;
  }

  if (Array.isArray(detail)) {
    return detail
      .map((item) => item.msg)
      .join(", ");
  }

  return error.message || "An unexpected error occurred.";
}

export function useExecution() {
  const [approvedReports, setApprovedReports] = useState([]);
  const [executionReports, setExecutionReports] = useState([]);
  const [executionResult, setExecutionResult] = useState(null);

  const [loadingApprovedReports, setLoadingApprovedReports] =
    useState(false);

  const [loadingHistory, setLoadingHistory] = useState(false);
  const [loadingReport, setLoadingReport] = useState(false);
  const [executing, setExecuting] = useState(false);
  const [error, setError] = useState("");

  const executionLock = useRef(false);
  const approvedRequestId = useRef(0);
  const reportRequestId = useRef(0);

  const loadApprovedReports = useCallback(async (projectId) => {
    const requestId = ++approvedRequestId.current;

    setApprovedReports([]);
    setError("");

    if (!projectId) {
      setLoadingApprovedReports(false);
      return [];
    }

    setLoadingApprovedReports(true);

    try {
      const result =
        await executionService.getApprovedReports(projectId);

      if (requestId !== approvedRequestId.current) {
        return [];
      }

      const reports = result.reports || [];

      setApprovedReports(reports);

      return reports;

    } catch (err) {
      if (requestId === approvedRequestId.current) {
        setError(getErrorMessage(err));
      }

      return [];

    } finally {
      if (requestId === approvedRequestId.current) {
        setLoadingApprovedReports(false);
      }
    }
  }, []);

  const loadExecutionReports = useCallback(async () => {
    setLoadingHistory(true);

    try {
      const result =
        await executionService.getExecutionReports();

      const reports = result.reports || [];

      setExecutionReports(reports);

      return reports;

    } catch (err) {
      setError(getErrorMessage(err));
      return [];

    } finally {
      setLoadingHistory(false);
    }
  }, []);

  const loadExecutionReport = useCallback(async (executionId) => {
    if (executionLock.current) {
      return null;
    }

    const requestId = ++reportRequestId.current;

    setLoadingReport(true);
    setError("");

    try {
      const result =
        await executionService.getExecutionReport(executionId);

      if (
        requestId !== reportRequestId.current ||
        executionLock.current
      ) {
        return null;
      }

      setExecutionResult(result);

      return result;

    } catch (err) {
      if (requestId === reportRequestId.current) {
        setError(getErrorMessage(err));
      }

      return null;

    } finally {
      if (requestId === reportRequestId.current) {
        setLoadingReport(false);
      }
    }
  }, []);

  const runExecution = useCallback(
    async (projectId, reviewId, headless = true) => {

      if (executionLock.current) {
        return null;
      }

      if (!projectId || !reviewId) {
        setError("Select a project and approved report.");
        return null;
      }

      executionLock.current = true;

      ++reportRequestId.current;
      setLoadingReport(false);
      setExecuting(true);
      setError("");
      setExecutionResult(null);

      try {
        const result = await executionService.runTests(
          projectId,
          reviewId,
          headless
        );

        setExecutionResult(result);

        await loadExecutionReports();

        return result;

      } catch (err) {
        setError(
          `${getErrorMessage(err)} Check execution history before retrying.`
        );

        return null;

      } finally {
        executionLock.current = false;
        setExecuting(false);
      }
    },
    [loadExecutionReports]
  );

  const clearError = useCallback(() => {
    setError("");
  }, []);

  const clearExecutionResult = useCallback(() => {
    if (!executionLock.current) {
      ++reportRequestId.current;
      setLoadingReport(false);
      setExecutionResult(null);
    }
  }, []);

  return {
    approvedReports,
    executionReports,
    executionResult,

    loadingApprovedReports,
    loadingHistory,
    loadingReport,
    executing,
    error,

    loadApprovedReports,
    loadExecutionReports,
    loadExecutionReport,
    runExecution,
    clearExecutionResult,
    clearError,
  };
}
