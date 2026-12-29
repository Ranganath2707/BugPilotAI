
import { useEffect, useState } from "react";

import {
  FileSpreadsheet,
  FileText,
  Download,
  Loader2,
  CheckCircle,
  AlertTriangle,
  RefreshCw,
  X,
} from "lucide-react";

import { useReports } from "../hooks/useReports";
import executionService from "../services/executionService";
import reportService from "../services/reportService";

const panel =
  "rounded-xl border border-app-border bg-app-panel p-5";

const field =
  "w-full rounded-lg border border-app-border bg-app-bg p-3 text-app-text-primary";

const button =
  "flex items-center justify-center gap-2 rounded-lg bg-purple-600 px-4 py-3 text-sm font-medium text-white disabled:opacity-40 disabled:cursor-not-allowed";

function ReportResult({
  result,
  type,
  busy,
  onDownload,
}) {
  const file = result?.report;

  if (!file) return null;

  return (
    <div className="mt-5 space-y-3 rounded-lg border border-green-500/30 bg-green-500/5 p-4">

      <p className="flex items-center gap-2 font-medium text-green-400">
        <CheckCircle size={18} />
        Report Generated Successfully
      </p>

      <p className="break-all text-sm">
        {file.file_name}
      </p>

      <p className="text-xs text-app-text-secondary">
        File size: {file.file_size_kb} KB
      </p>

      <button
        className={button}
        disabled={busy}
        onClick={() =>
          onDownload(type, file.file_name)
        }
      >
        <Download size={18} />
        Download {type.toUpperCase()}
      </button>
    </div>
  );
}

export default function Reports() {
  const {
    excelReport,
    pdfReport,
    activeOperation,
    error,
    generateExcel,
    generatePDF,
    downloadReport,
    resetReports,
    clearError,
  } = useReports();

  const [executions, setExecutions] = useState([]);
  const [executionId, setExecutionId] = useState("");
  const [execution, setExecution] = useState(null);

  const [scenarioGenerationId, setScenarioGenerationId] =
    useState("");

  const [testCaseGenerationId, setTestCaseGenerationId] =
    useState("");

  const [loading, setLoading] = useState(true);
  const [loadingDetails, setLoadingDetails] =
    useState(false);

  const [localError, setLocalError] = useState("");
  const [refreshKey, setRefreshKey] = useState(0);

  const busy = Boolean(activeOperation);

  useEffect(() => {
    const controller = new AbortController();

    async function loadExecutions() {
      setLoading(true);

      try {
        const result =
          await executionService.getExecutionReports(
            controller.signal
          );

        if (!controller.signal.aborted) {
          setExecutions(result.reports || []);
        }
      } catch (err) {
        if (!controller.signal.aborted) {
          setLocalError(
            err.message || "Unable to load reports."
          );
        }
      } finally {
        if (!controller.signal.aborted) {
          setLoading(false);
        }
      }
    }

    loadExecutions();

    return () => controller.abort();
  }, [refreshKey]);

  useEffect(() => {
    const controller = new AbortController();

    async function loadDetails() {
      setExecution(null);
      setScenarioGenerationId("");
      setTestCaseGenerationId("");
      setLocalError("");

      if (!executionId) {
        setLoadingDetails(false);
        return;
      }

      setLoadingDetails(true);

      try {
        const report =
          await executionService.getExecutionReport(
            executionId,
            controller.signal
          );

        if (controller.signal.aborted) return;

        setExecution(report);

        const caseGeneration =
          report.source_generation_id || "";

        setTestCaseGenerationId(caseGeneration);

        if (
          /^TCGEN_[A-F0-9]{32}$/.test(caseGeneration)
        ) {
          const caseReport =
            await reportService.getTestCaseGeneration(
              caseGeneration
            );

          if (!controller.signal.aborted) {
            setScenarioGenerationId(
              caseReport.source_scenario_generation_id || ""
            );
          }
        }
      } catch (err) {
        if (!controller.signal.aborted) {
          const detail = err.response?.data?.detail;

          setLocalError(
            typeof detail === "string"
              ? detail
              : err.message || "Unable to load execution details."
          );
        }
      } finally {
        if (!controller.signal.aborted) {
          setLoadingDetails(false);
        }
      }
    }

    loadDetails();

    return () => controller.abort();
  }, [executionId]);

  const excelReady =
    execution?.execution_id === executionId &&
    /^TCGEN_[A-F0-9]{32}$/.test(testCaseGenerationId) &&
    /^GEN_[A-F0-9]{32}$/.test(scenarioGenerationId);

  function changeExecution(value) {
    setExecutionId(value);
    resetReports();
  }

  function handleExcel() {
    if (!excelReady || busy) return;

    generateExcel({
      scenarioGenerationId,
      testCaseGenerationId,
      executionId,
    });
  }

  function handlePDF() {
    if (
      busy ||
      execution?.execution_id !== executionId
    ) {
      return;
    }

    generatePDF(executionId);
  }

  return (
    <div className="space-y-6">

      <div className="flex items-center gap-3">
        <FileText size={28} className="text-purple-400" />

        <div>
          <h1 className="text-2xl font-bold">
            Reports
          </h1>

          <p className="mt-1 text-sm text-app-text-secondary">
            Generate professional testing documentation.
          </p>
        </div>
      </div>

      {(error || localError) && (
        <div className="flex justify-between gap-3 rounded-lg border border-red-500/30 bg-red-500/10 p-4 text-red-400">

          <span>{error || localError}</span>

          <button
            aria-label="Dismiss error"
            onClick={() => {
              clearError();
              setLocalError("");
            }}
          >
            <X size={18} />
          </button>
        </div>
      )}

      <div className="flex gap-3 rounded-lg border border-amber-500/30 bg-amber-500/10 p-4 text-sm text-amber-400">
        <AlertTriangle size={20} />

        <p>
          Excel and PDF reports currently include defect
          records from all database projects. The defect
          sections are not project-specific.
        </p>
      </div>

      {/* Select execution */}

      <section className={panel}>

        <div className="mb-5 flex items-center justify-between">
          <h2 className="text-lg font-semibold">
            Report Configuration
          </h2>

          <button
            disabled={busy || loading}
            onClick={() =>
              setRefreshKey((previous) => previous + 1)
            }
            className="flex items-center gap-2 text-sm text-purple-400"
          >
            <RefreshCw size={16} />
            Refresh
          </button>
        </div>

        <label className="block text-sm">
          Select Execution Report

          <select
            className={`${field} mt-2`}
            value={executionId}
            disabled={loading || busy}
            onChange={(event) =>
              changeExecution(event.target.value)
            }
          >
            <option value="">
              {loading
                ? "Loading executions..."
                : "Select execution report"}
            </option>

            {executions.map((item) => (
              <option
                key={item.execution_id}
                value={item.execution_id}
              >
                {item.application_name || "Execution"} |
                {item.summary?.total_test_cases ?? 0} cases |
                {item.execution_id.slice(-8)}
              </option>
            ))}
          </select>
        </label>

        {loadingDetails && (
          <p className="mt-4 flex items-center gap-2 text-purple-400">
            <Loader2 size={18} className="animate-spin" />
            Loading execution details...
          </p>
        )}

        {execution && (
          <div className="mt-5 space-y-3">

            <div className="grid grid-cols-2 gap-3 md:grid-cols-4">

              {[
                ["Total", execution.summary?.total_test_cases, "text-purple-400"],
                ["Passed", execution.summary?.passed, "text-green-400"],
                ["Failed", execution.summary?.failed, "text-red-400"],
                ["Errors", execution.summary?.errors, "text-amber-400"],
              ].map(([label, value, color]) => (
                <div
                  key={label}
                  className="rounded-lg bg-app-bg p-4"
                >
                  <p className="text-sm text-app-text-secondary">
                    {label}
                  </p>

                  <p className={`mt-2 text-2xl font-bold ${color}`}>
                    {value ?? 0}
                  </p>
                </div>
              ))}
            </div>

            <div className="space-y-2 break-all rounded-lg border border-app-border p-4 text-xs">

              <p>
                Execution ID: {execution.execution_id}
              </p>

              <p>
                Scenario Generation:{" "}
                {scenarioGenerationId || "Unavailable"}
              </p>

              <p>
                Test Case Generation:{" "}
                {testCaseGenerationId || "Unavailable"}
              </p>

              <p>
                Pass Percentage:{" "}
                {execution.summary?.pass_percentage ?? 0}%
              </p>
            </div>
          </div>
        )}
      </section>

      {busy && (
        <div className="flex items-center gap-3 rounded-lg bg-purple-500/10 p-4 text-purple-400">
          <Loader2 className="animate-spin" size={20} />
          {activeOperation}...
        </div>
      )}

      {/* Reports */}

      <div className="grid gap-5 lg:grid-cols-2">

        <section className={panel}>

          <FileSpreadsheet
            size={36}
            className="mb-4 text-green-400"
          />

          <h2 className="text-lg font-semibold">
            Excel Testing Report
          </h2>

          <p className="my-3 text-sm text-app-text-secondary">
            Generate a structured Excel workbook containing
            test scenarios, test cases, results and evidence.
          </p>

          <div className="mb-5 space-y-2 text-sm">
            {[
              "Dashboard",
              "Test Scenarios",
              "Test Cases",
              "Execution Results",
              "Defect Report",
              "Evidence",
            ].map((item) => (
              <p
                key={item}
                className="flex items-center gap-2"
              >
                <CheckCircle
                  size={16}
                  className="text-green-400"
                />
                {item}
              </p>
            ))}
          </div>

          {execution &&
            !excelReady &&
            !loadingDetails && (
              <p className="mb-4 text-sm text-amber-400">
                Excel generation requires matching
                scenario and test case generations.
                Select an AI-generated execution report.
              </p>
            )}

          <button
            className={button}
            disabled={
              busy ||
              loadingDetails ||
              !excelReady
            }
            onClick={handleExcel}
          >
            <FileSpreadsheet size={18} />
            Generate Excel Report
          </button>

          <ReportResult
            result={
              excelReport?.execution_id === executionId
                ? excelReport
                : null
            }
            type="excel"
            busy={busy}
            onDownload={downloadReport}
          />
        </section>

        <section className={panel}>

          <FileText
            size={36}
            className="mb-4 text-red-400"
          />

          <h2 className="text-lg font-semibold">
            PDF Testing Report
          </h2>

          <p className="my-3 text-sm text-app-text-secondary">
            Generate a professional report containing
            execution summaries, charts, defect analysis
            and available screenshot evidence.
          </p>

          <div className="mb-5 space-y-2 text-sm">
            {[
              "Execution Summary",
              "Pass and Failure Analysis",
              "Testing Charts",
              "Defect Summary",
              "Screenshot Evidence",
            ].map((item) => (
              <p
                key={item}
                className="flex items-center gap-2"
              >
                <CheckCircle
                  size={16}
                  className="text-red-400"
                />
                {item}
              </p>
            ))}
          </div>

          <button
            className={button}
            disabled={
              busy ||
              loadingDetails ||
              !execution ||
              execution.execution_id !== executionId
            }
            onClick={handlePDF}
          >
            <FileText size={18} />
            Generate PDF Report
          </button>

          <ReportResult
            result={
              pdfReport?.execution_id === executionId
                ? pdfReport
                : null
            }
            type="pdf"
            busy={busy}
            onDownload={downloadReport}
          />
        </section>
      </div>
    </div>
  );
}
