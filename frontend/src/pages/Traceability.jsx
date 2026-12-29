
import { useEffect, useState } from "react";

import {
  GitBranch,
  Download,
  Loader2,
  AlertTriangle,
  CheckCircle,
  FileSpreadsheet,
  X,
} from "lucide-react";

import { useReports } from "../hooks/useReports";
import executionService from "../services/executionService";

const panel =
  "rounded-xl border border-app-border bg-app-panel p-5";

const field =
  "w-full rounded-lg border border-app-border bg-app-bg p-3 text-app-text-primary";

const button =
  "flex items-center justify-center gap-2 rounded-lg bg-purple-600 px-4 py-3 text-sm font-medium text-white disabled:opacity-40 disabled:cursor-not-allowed";

function StatusBadge({ status }) {
  const colors = {
    PASS: "bg-green-500/10 text-green-400",
    FAIL: "bg-red-500/10 text-red-400",
    ERROR: "bg-amber-500/10 text-amber-400",
    UNCOVERED: "bg-red-500/10 text-red-400",
    NOT_EXECUTED: "bg-gray-500/10 text-gray-400",
    PARTIALLY_EXECUTED: "bg-blue-500/10 text-blue-400",
  };

  return (
    <span
      className={`rounded-full px-3 py-1 text-xs font-medium ${
        colors[status] || colors.NOT_EXECUTED
      }`}
    >
      {status?.replaceAll("_", " ") || "UNKNOWN"}
    </span>
  );
}

function Metric({ label, value, color }) {
  return (
    <div className={panel}>
      <p className="text-sm text-app-text-secondary">
        {label}
      </p>

      <p className={`mt-3 text-3xl font-bold ${color}`}>
        {value}
      </p>
    </div>
  );
}

export default function Traceability() {
  const {
    rtmReport,
    rtmData,
    activeOperation,
    error,
    generateRTM,
    downloadReport,
    resetReports,
    clearError,
  } = useReports();

  const [executions, setExecutions] = useState([]);
  const [registrationId, setRegistrationId] = useState("");
  const [boundaryId, setBoundaryId] = useState("");
  const [statusFilter, setStatusFilter] = useState("ALL");

  const [loading, setLoading] = useState(true);
  const [localError, setLocalError] = useState("");

  const busy = Boolean(activeOperation);

  useEffect(() => {
    const controller = new AbortController();

    async function loadExecutions() {
      try {
        const result =
          await executionService.getExecutionReports(
            controller.signal
          );

        const reports = await Promise.allSettled(
          (result.reports || []).map((item) =>
            executionService.getExecutionReport(
              item.execution_id,
              controller.signal
            )
          )
        );

        if (controller.signal.aborted) return;

        const eligible = reports
          .filter((item) => item.status === "fulfilled")
          .map((item) => item.value)
          .map((report) => {
            const source = String(report.source_file || "")
              .replaceAll("\\", "/")
              .toLowerCase();

            let suite = "";

            if (
              source === "test_data/registration_tests.json" ||
              source.endsWith("/test_data/registration_tests.json")
            ) {
              suite = "REGISTRATION";
            }

            if (
              source === "test_data/boundary_tests.json" ||
              source.endsWith("/test_data/boundary_tests.json")
            ) {
              suite = "BOUNDARY";
            }

            return { ...report, suite };
          })
          .filter((report) => report.suite);

        setExecutions(eligible);

        if (
          reports.some(
            (item) => item.status === "rejected"
          )
        ) {
          setLocalError(
            "Some historical execution reports could not be loaded."
          );
        }
      } catch (err) {
        if (!controller.signal.aborted) {
          setLocalError(
            err.message || "Unable to load executions."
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
  }, []);

  const registrationReports = executions.filter(
    (report) => report.suite === "REGISTRATION"
  );

  const boundaryReports = executions.filter(
    (report) => report.suite === "BOUNDARY"
  );

  const selectedIds = [
    registrationId,
    boundaryId,
  ].filter(Boolean);

  const summary = rtmReport?.summary || {};

  const matrix = rtmData?.traceability_matrix || [];

  const filteredRows = matrix.filter(
    (row) =>
      statusFilter === "ALL" ||
      row.requirement_status === statusFilter
  );

  const coverage =
    Number(summary.requirement_coverage_percentage) || 0;

  const executionCoverage =
    Number(summary.test_execution_percentage) || 0;

  function handleGenerate() {
    if (!selectedIds.length || busy) return;

    setStatusFilter("ALL");

    generateRTM(selectedIds);
  }

  function changeRegistration(value) {
    setRegistrationId(value);
    resetReports();
  }

  function changeBoundary(value) {
    setBoundaryId(value);
    resetReports();
  }

  return (
    <div className="space-y-6">

      <div className="flex items-center gap-3">
        <GitBranch size={28} className="text-purple-400" />

        <div>
          <h1 className="text-2xl font-bold">
            Requirements Traceability
          </h1>

          <p className="mt-1 text-sm text-app-text-secondary">
            Map requirements to test cases and execution results.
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
          The current RTM supports predefined registration
          and boundary test suites. AI-generated test
          suites require additional requirement mappings.
        </p>
      </div>

      {/* Execution selection */}

      <section className={panel}>
        <h2 className="mb-5 text-lg font-semibold">
          Traceability Configuration
        </h2>

        <div className="grid gap-4 md:grid-cols-2">

          <label className="block text-sm">
            Registration Execution

            <select
              className={`${field} mt-2`}
              value={registrationId}
              disabled={loading || busy}
              onChange={(event) =>
                changeRegistration(event.target.value)
              }
            >
              <option value="">Select registration run</option>

              {registrationReports.map((report) => (
                <option
                  key={report.execution_id}
                  value={report.execution_id}
                >
                  {report.summary?.total_test_cases ?? 0} cases |
                  {report.summary?.pass_percentage ?? 0}% passed |
                  {report.execution_id.slice(-8)}
                </option>
              ))}
            </select>
          </label>

          <label className="block text-sm">
            Boundary Execution

            <select
              className={`${field} mt-2`}
              value={boundaryId}
              disabled={loading || busy}
              onChange={(event) =>
                changeBoundary(event.target.value)
              }
            >
              <option value="">Select boundary run</option>

              {boundaryReports.map((report) => (
                <option
                  key={report.execution_id}
                  value={report.execution_id}
                >
                  {report.summary?.total_test_cases ?? 0} cases |
                  {report.summary?.pass_percentage ?? 0}% passed |
                  {report.execution_id.slice(-8)}
                </option>
              ))}
            </select>
          </label>
        </div>

        <p className="my-4 text-sm text-app-text-secondary">
          Select one execution per suite to avoid duplicate
          test case execution results.
        </p>

        {loading && (
          <p className="mb-4 text-sm text-purple-400">
            Loading eligible executions...
          </p>
        )}

        {!loading && !executions.length && (
          <p className="mb-4 text-sm text-amber-400">
            No eligible historical executions found.
          </p>
        )}

        <button
          className={button}
          disabled={
            busy || loading || !selectedIds.length
          }
          onClick={handleGenerate}
        >
          <GitBranch size={18} />
          Generate Traceability Matrix
        </button>
      </section>

      {busy && (
        <div className="flex items-center gap-3 rounded-lg bg-purple-500/10 p-4 text-purple-400">
          <Loader2 className="animate-spin" size={20} />
          {activeOperation}...
        </div>
      )}

      {rtmReport && (
        <>
          {/* Summary metrics */}

          <div className="grid grid-cols-2 gap-4 xl:grid-cols-4">
            <Metric
              label="Total Requirements"
              value={summary.total_requirements ?? 0}
              color="text-purple-400"
            />

            <Metric
              label="Covered Requirements"
              value={summary.covered_requirements ?? 0}
              color="text-green-400"
            />

            <Metric
              label="Uncovered Requirements"
              value={summary.uncovered_requirements ?? 0}
              color="text-red-400"
            />

            <Metric
              label="Requirement Coverage"
              value={`${coverage}%`}
              color="text-blue-400"
            />
          </div>

          {/* Coverage charts */}

          <section className={panel}>
            <h2 className="mb-5 text-lg font-semibold">
              Coverage Analysis
            </h2>

            {[
              {
                label: "Requirement Mapping Coverage",
                value: coverage,
                color: "bg-green-500",
              },
              {
                label: "Mapped Test Execution Coverage",
                value: executionCoverage,
                color: "bg-blue-500",
              },
            ].map((item) => (
              <div className="mb-5" key={item.label}>
                <div className="mb-2 flex justify-between text-sm">
                  <span>{item.label}</span>
                  <span>{item.value}%</span>
                </div>

                <div className="h-3 overflow-hidden rounded-full bg-gray-700">
                  <div
                    className={`h-full rounded-full ${item.color}`}
                    style={{
                      width: `${Math.max(
                        0,
                        Math.min(100, item.value)
                      )}%`,
                    }}
                  />
                </div>
              </div>
            ))}

            <div className="grid grid-cols-2 gap-4 md:grid-cols-4">
              {[
                ["Passed", summary.passed_requirements],
                ["Failed", summary.failed_requirements],
                ["Errors", summary.error_requirements],
                ["Not Executed", summary.not_executed_requirements],
                ["Partial", summary.partially_executed_requirements],
                ["Mapped Cases", summary.total_mapped_test_cases],
                ["Executed Cases", summary.executed_mapped_test_cases],
              ].map(([label, value]) => (
                <div
                  key={label}
                  className="rounded-lg bg-app-bg p-3"
                >
                  <p className="text-xs text-app-text-secondary">
                    {label}
                  </p>

                  <p className="mt-2 text-xl font-semibold">
                    {value ?? 0}
                  </p>
                </div>
              ))}
            </div>
          </section>

          {/* Traceability matrix */}

          <section className={panel}>
            <div className="mb-5 flex flex-wrap items-center justify-between gap-3">
              <h2 className="text-lg font-semibold">
                Requirements Traceability Matrix
              </h2>

              <select
                className="rounded-lg border border-app-border bg-app-bg p-2"
                value={statusFilter}
                onChange={(event) =>
                  setStatusFilter(event.target.value)
                }
              >
                {[
                  "ALL",
                  "PASS",
                  "FAIL",
                  "ERROR",
                  "UNCOVERED",
                  "NOT_EXECUTED",
                  "PARTIALLY_EXECUTED",
                ].map((status) => (
                  <option key={status} value={status}>
                    {status.replaceAll("_", " ")}
                  </option>
                ))}
              </select>
            </div>

            <div className="overflow-x-auto">
              <table className="w-full text-left text-sm">
                <thead className="border-b border-app-border">
                  <tr>
                    {[
                      "Requirement",
                      "Title",
                      "Priority",
                      "Mapped Cases",
                      "Status",
                      "Linked Defects",
                    ].map((heading) => (
                      <th
                        className="px-3 py-3"
                        key={heading}
                      >
                        {heading}
                      </th>
                    ))}
                  </tr>
                </thead>

                <tbody>
                  {filteredRows.map((row) => (
                    <tr
                      key={row.requirement_id}
                      className="border-b border-app-border align-top"
                    >
                      <td className="px-3 py-4 text-purple-400">
                        {row.requirement_id}
                      </td>

                      <td className="min-w-64 px-3 py-4">
                        <p className="font-medium">
                          {row.title}
                        </p>

                        <details className="mt-2">
                          <summary className="cursor-pointer text-xs text-purple-400">
                            View requirement details
                          </summary>

                          <p className="mt-3 text-sm">
                            {row.description}
                          </p>

                          {(row.linked_test_cases || []).map(
                            (test) => (
                              <div
                                key={test.test_case_id}
                                className="mt-3 space-y-2 rounded-lg bg-app-bg p-3 text-xs"
                              >
                                <p className="font-semibold">
                                  {test.test_case_id}
                                </p>

                                <p>{test.scenario}</p>

                                <StatusBadge
                                  status={test.execution_status}
                                />

                                <p>
                                  Expected: {test.expected_result}
                                </p>

                                <p>
                                  Actual: {test.actual_result || "Not executed"}
                                </p>
                              </div>
                            )
                          )}
                        </details>
                      </td>

                      <td className="px-3 py-4">
                        {row.priority}
                      </td>

                      <td className="px-3 py-4">
                        <p>{row.mapped_test_cases}</p>

                        <p className="mt-2 text-xs">
                          {(row.test_case_ids || []).join(", ")}
                        </p>
                      </td>

                      <td className="px-3 py-4">
                        <StatusBadge
                          status={row.requirement_status}
                        />
                      </td>

                      <td className="px-3 py-4">
                        <p>{row.linked_defect_count ?? 0}</p>

                        <p className="mt-2 text-xs">
                          {(row.linked_defect_ids || []).join(", ")}
                        </p>
                      </td>
                    </tr>
                  ))}
                </tbody>
              </table>

              {!filteredRows.length && (
                <p className="py-8 text-center text-sm text-app-text-secondary">
                  {rtmData
                    ? "No matching requirements."
                    : "Matrix preview unavailable. Download the report instead."}
                </p>
              )}
            </div>
          </section>

          {/* Coverage gaps */}

          <section className={panel}>
            <h2 className="mb-4 text-lg font-semibold">
              Coverage Gaps
            </h2>

            {matrix
              .filter(
                (row) =>
                  row.requirement_status === "UNCOVERED"
              )
              .map((row) => (
                <div
                  key={row.requirement_id}
                  className="mb-3 rounded-lg border border-amber-500/20 bg-amber-500/5 p-4"
                >
                  <p className="font-medium text-amber-400">
                    {row.requirement_id} — {row.title}
                  </p>

                  <p className="mt-2 text-sm">
                    {row.description}
                  </p>

                  <p className="mt-2 text-xs text-app-text-secondary">
                    Recommended action: Create and review test cases.
                  </p>
                </div>
              ))}

            {summary.uncovered_requirements === 0 && (
              <p className="text-sm text-green-400">
                All requirements have mapped test cases.
              </p>
            )}
          </section>

          {/* RTM downloads */}

          <section className={panel}>
            <h2 className="mb-4 flex items-center gap-2 font-semibold text-green-400">
              <CheckCircle size={20} />
              RTM Generated Successfully
            </h2>

            <p className="mb-4 break-all text-xs">
              {rtmReport.rtm_id}
            </p>

            <div className="flex flex-wrap gap-3">
              <button
                className={button}
                disabled={
                  busy || !rtmReport.excel_report?.file_name
                }
                onClick={() =>
                  downloadReport(
                    "rtm-excel",
                    rtmReport.excel_report.file_name
                  )
                }
              >
                <FileSpreadsheet size={18} />
                Download RTM Excel
              </button>

              <button
                className={button}
                disabled={
                  busy || !rtmReport.json_report?.file_name
                }
                onClick={() =>
                  downloadReport(
                    "rtm-json",
                    rtmReport.json_report.file_name
                  )
                }
              >
                <Download size={18} />
                Download RTM JSON
              </button>
            </div>
          </section>
        </>
      )}
    </div>
  );
}
