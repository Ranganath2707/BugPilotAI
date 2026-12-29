
import {
  useCallback,
  useEffect,
  useRef,
  useState,
} from "react";

import defectService from "../services/defectService";

const initialFilters = {
  project_id: "",
  status: "",
  severity: "",
  priority: "",
  search: "",
};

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

  return error.message || "Defect operation failed.";
}

export function useDefects() {

  const [filters, setFilters] = useState(initialFilters);
  const [defects, setDefects] = useState([]);
  const [statistics, setStatistics] = useState(null);
  const [selectedDefect, setSelectedDefect] = useState(null);
  const [history, setHistory] = useState(null);

  const [loading, setLoading] = useState(true);
  const [loadingDetails, setLoadingDetails] = useState(false);
  const [activeOperation, setActiveOperation] = useState("");
  const [error, setError] = useState("");
  const [refreshKey, setRefreshKey] = useState(0);

  const operationLock = useRef(false);
  const detailController = useRef(null);

  // Fetch defect records and project statistics

  useEffect(() => {

    const controller = new AbortController();

    async function loadData() {
      setLoading(true);
      setError("");

      try {

        const [listResult, statsResult] =
          await Promise.all([
            defectService.getDefects(
              filters,
              controller.signal
            ),
            defectService.getStatistics(
              filters.project_id,
              controller.signal
            ),
          ]);

        if (controller.signal.aborted) return;

        setDefects(listResult.defects || []);
        setStatistics(statsResult);

      } catch (err) {

        if (!controller.signal.aborted) {
          setError(getErrorMessage(err));
        }

      } finally {

        if (!controller.signal.aborted) {
          setLoading(false);
        }
      }
    }

    loadData();

    return () => controller.abort();

  }, [filters, refreshKey]);

  // Cancel pending detail request on unmount

  useEffect(() => {
    return () => {
      detailController.current?.abort();
    };
  }, []);

  // Filtering

  const updateFilters = useCallback((changes) => {

    detailController.current?.abort();
    setSelectedDefect(null);
    setHistory(null);
    setLoadingDetails(false);

    setFilters((previous) => ({
      ...previous,
      ...changes,
    }));

  }, []);

  const resetFilters = useCallback(() => {

    detailController.current?.abort();
    setSelectedDefect(null);
    setHistory(null);
    setLoadingDetails(false);

    setFilters({ ...initialFilters });

  }, []);

  const refresh = useCallback(() => {
    setRefreshKey((previous) => previous + 1);
  }, []);

  // Load individual defect details and history

  const openDefect = useCallback(async (defectId) => {

    detailController.current?.abort();

    const controller = new AbortController();

    detailController.current = controller;

    setLoadingDetails(true);
    setError("");
    setSelectedDefect(null);
    setHistory(null);

    try {

      const [detail, auditHistory] =
        await Promise.all([
          defectService.getDefect(
            defectId,
            controller.signal
          ),
          defectService.getHistory(
            defectId,
            controller.signal
          ),
        ]);

      if (controller.signal.aborted) return null;

      setSelectedDefect(detail.defect || detail);
      setHistory(auditHistory);

      return detail;

    } catch (err) {

      if (!controller.signal.aborted) {
        setError(getErrorMessage(err));
      }

      return null;

    } finally {

      if (!controller.signal.aborted) {
        setLoadingDetails(false);
      }
    }

  }, []);

  const closeDefect = useCallback(() => {

    detailController.current?.abort();

    setSelectedDefect(null);
    setHistory(null);
    setLoadingDetails(false);

  }, []);

  // Shared defect mutation handler

  const runOperation = useCallback(
    async (operation, defectId, callback) => {

      if (operationLock.current) return null;

      operationLock.current = true;

      setActiveOperation(operation);
      setError("");

      try {

        const result = await callback();

        refresh();

        if (defectId) {
          await openDefect(defectId);
        }

        return result;

      } catch (err) {

        setError(getErrorMessage(err));

        return null;

      } finally {

        operationLock.current = false;
        setActiveOperation("");
      }
    },
    [refresh, openDefect]
  );

  // Review defect

  const reviewDefect = useCallback(
    (defectId, decision, reviewer, comments) =>
      runOperation("REVIEW", defectId, () =>
        defectService.reviewDefect(
          defectId,
          decision,
          reviewer,
          comments
        )
      ),
    [runOperation]
  );

  // Assign defect

  const assignDefect = useCallback(
    (defectId, developer, changedBy) =>
      runOperation("ASSIGN", defectId, () =>
        defectService.assignDefect(
          defectId,
          developer,
          changedBy
        )
      ),
    [runOperation]
  );

  // Update defect status

  const updateStatus = useCallback(
    (defectId, newStatus, changedBy, comments) =>
      runOperation("STATUS_UPDATE", defectId, () =>
        defectService.updateStatus(
          defectId,
          newStatus,
          changedBy,
          comments
        )
      ),
    [runOperation]
  );

  const clearError = useCallback(() => {
    setError("");
  }, []);

  return {

    filters,
    defects,
    statistics,
    selectedDefect,
    history,

    loading,
    loadingDetails,
    activeOperation,
    error,

    updateFilters,
    resetFilters,
    refresh,
    openDefect,
    closeDefect,
    reviewDefect,
    assignDefect,
    updateStatus,
    clearError,
  };
}
