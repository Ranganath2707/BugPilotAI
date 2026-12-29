
import {
  useCallback,
  useRef,
  useState,
} from "react";

import reportService from "../services/reportService";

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

  return error.message || "Report operation failed.";
}

export function useReports() {
  const [excelReport, setExcelReport] = useState(null);
  const [pdfReport, setPDFReport] = useState(null);
  const [rtmReport, setRTMReport] = useState(null);
  const [rtmData, setRTMData] = useState(null);

  const [activeOperation, setActiveOperation] =
    useState("");

  const [error, setError] = useState("");

  const operationLock = useRef(false);

  const runOperation = useCallback(
    async (name, callback) => {

      if (operationLock.current) {
        return null;
      }

      operationLock.current = true;

      setActiveOperation(name);
      setError("");

      try {
        return await callback();

      } catch (err) {
        setError(getErrorMessage(err));
        return null;

      } finally {
        operationLock.current = false;
        setActiveOperation("");
      }
    },
    []
  );

  // Excel generation

  const generateExcel = useCallback(
    (configuration) =>
      runOperation("GENERATING EXCEL", async () => {

        setExcelReport(null);

        const result =
          await reportService.generateExcelReport(
            configuration
          );

        setExcelReport(result);

        return result;
      }),
    [runOperation]
  );

  // PDF generation

  const generatePDF = useCallback(
    (executionId) =>
      runOperation("GENERATING PDF", async () => {

        setPDFReport(null);

        const result =
          await reportService.generatePDFReport(
            executionId
          );

        setPDFReport(result);

        return result;
      }),
    [runOperation]
  );

  // Requirements traceability matrix

  const generateRTM = useCallback(
    (executionIds) =>
      runOperation("GENERATING RTM", async () => {

        setRTMReport(null);
        setRTMData(null);

        const result =
          await reportService.generateRTMReport(
            executionIds
          );

        setRTMReport(result);

        if (result.json_report?.file_name) {

          try {
            const data =
              await reportService.getRTMData(
                result.json_report.file_name
              );

            setRTMData(data);

          } catch (err) {
            setError(
              "RTM generated, but preview could not be loaded: " +
              getErrorMessage(err)
            );
          }
        }

        return result;
      }),
    [runOperation]
  );

  // Download generated reports

  const downloadReport = useCallback(
    (reportType, filename) =>
      runOperation("DOWNLOADING REPORT", async () => {

        await reportService.downloadReport(
          reportType,
          filename
        );

        return true;
      }),
    [runOperation]
  );

  const clearError = useCallback(() => {
    setError("");
  }, []);

  const resetReports = useCallback(() => {

    if (operationLock.current) return;

    setExcelReport(null);
    setPDFReport(null);
    setRTMReport(null);
    setRTMData(null);
    setError("");

  }, []);

  return {
    excelReport,
    pdfReport,
    rtmReport,
    rtmData,

    activeOperation,
    error,

    generateExcel,
    generatePDF,
    generateRTM,
    downloadReport,
    resetReports,
    clearError,
  };
}
