
import { useEffect, useState } from "react";
import {
  Play,
  RefreshCw,
  CheckCircle,
  XCircle,
  AlertTriangle,
  Clock,
  History,
  Image,
  X,
  Loader2,
  ShieldCheck,
} from "lucide-react";

import { useProjects } from "../hooks/useProjects";
import { useExecution } from "../hooks/useExecution";
import executionService from "../services/executionService";

const panel =
  "rounded-xl border border-app-border bg-app-panel p-5";

const field =
  "w-full rounded-lg border border-app-border bg-app-bg px-3 py-3 text-app-text-primary";

function StatCard({ label, value, icon: Icon, color }) {
  return (
    <div className={panel}>
      <div className="flex items-center justify-between">
        <p className="text-sm text-app-text-secondary">
          {label}
        </p>
        <Icon size={20} className={color} />
      </div>

      <p className={`mt-3 text-3xl font-bold ${color}`}>
        {value}
      </p>
    </div>
  );
}

function StatusBadge({ status }) {
  const colors = {
    PASS: "bg-green-500/10 text-green-400",
    FAIL: "bg-red-500/10 text-red-400",
    ERROR: "bg-amber-500/10 text-amber-400",
    NOT_EXECUTED: "bg-gray-500/10 text-gray-400",
  };

  return (
    <span
      className={`rounded-full px-3 py-1 text-xs font-semibold ${
        colors[status] || colors.NOT_EXECUTED
      }`}
    >
      {status}
    </span>
  );
}

export default function TestExecution() {
  const { projects } = useProjects();

  const {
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
  } = useExecution();

  const [projectId, setProjectId] = useState("");
  const [reviewId, setReviewId] = useState("");
  const [headless, setHeadless] = useState(true);
  const [statusFilter, setStatusFilter] = useState("ALL");
  const [screenshot, setScreenshot] = useState(null);
  const [imageError, setImageError] = useState(false);
  const [elapsed, setElapsed] = useState(0);

  const activeProjects = (projects || []).filter(
    (project) => project.status === "ACTIVE"
  );

  useEffect(() => {
    loadExecutionReports();
  }, [loadExecutionReports]);

  useEffect(() => {
    loadApprovedReports(projectId);
  }, [projectId, loadApprovedReports]);

  useEffect(() => {
    if (!executing) return;

    const started = Date.now();

    const timer = setInterval(() => {
      setElapsed(
        Math.floor((Date.now() - started) / 1000)
      );
    }, 1000);

    return () => clearInterval(timer);
  }, [executing]);

  const selectedReport = approvedReports.find(
    (report) => report.review_id === reviewId
  );

  const summary = executionResult?.summary || {};

  const results = (
    executionResult?.test_results || []
  ).map((result, index) => ({
    ...result,
    resultIndex: index,
  }));

  const filteredResults = results.filter(
    (result) =>
      statusFilter === "ALL" ||
      result.status === statusFilter
  );

  function handleProjectChange(value) {
    setProjectId(value);
    setReviewId("");
    setStatusFilter("ALL");
    clearExecutionResult();
    clearError();
  }

  async function handleExecute() {
    if (!selectedReport || executing) return;

    const confirmed = window.confirm(
      `Execute ${selectedReport.total_test_cases} approved test cases?`
    );

    if (!confirmed) return;

    setElapsed(0);
    setStatusFilter("ALL");
    setScreenshot(null);

    await runExecution(projectId, reviewId, headless);
  }

  function openScreenshot(result) {
    setImageError(false);

    setScreenshot({
      title: result.test_case_id,
      url: executionService.getScreenshotUrl(
        executionResult.execution_id,
        result.resultIndex
      ),
    });
  }

  const passPercentage = Math.min(
    100,
    Math.max(0, Number(summary.pass_percentage) || 0)
  );

  return (
    <div className="space-y-6">

      {/* Page heading */}

      <div>
        <div className="flex items-center gap-3">
          <Play className="text-purple-400" size={28} />

          <h1 className="text-2xl font-bold">
            Test Execution
          </h1>
        </div>

        <p className="mt-2 text-sm text-app-text-secondary">
          Execute approved test cases using Playwright and
          analyze automation results.
        </p>
      </div>

      {/* Error notification */}

      {error && (
        <div className="flex items-start justify-between gap-3 rounded-xl border border-red-500/30 bg-red-500/10 p-4 text-red-400">
          <span>{error}</span>

          <button onClick={clearError}>
            <X size={18} />
          </button>
        </div>
      )}

      {/* Execution configuration */}

      <section className={panel}>
        <h2 className="mb-5 text-lg font-semibold">
          Execution Configuration
        </h2>

        <div className="grid gap-5 md:grid-cols-2">

          <div>
            <label className="mb-2 block text-sm">
              Select Project
            </label>

            <select
              className={field}
              value={projectId}
              disabled={executing}
              onChange={(event) =>
                handleProjectChange(event.target.value)
              }
            >
              <option value="">Select a project</option>

              {activeProjects.map((project) => (
                <option
                  key={project.id}
                  value={project.id}
                >
                  {project.name || project.project_name}
                </option>
              ))}
            </select>
          </div>

          <div>
            <label className="mb-2 block text-sm">
              Approved Review Report
            </label>

            <select
              className={field}
              value={reviewId}
              disabled={
                executing ||
                !projectId ||
                loadingApprovedReports
              }
              onChange={(event) =>
                setReviewId(event.target.value)
              }
            >
              <option value="">
                {loadingApprovedReports
                  ? "Loading approved reports..."
                  : "Select approved report"}
              </option>

              {approvedReports.map((report) => (
                <option
                  key={report.review_id}
                  value={report.review_id}
                >
                  {report.application_name} |{" "}
                  {report.total_test_cases} cases |{" "}
                  {report.review_id.slice(-8)}
                </option>
              ))}
            </select>

            {projectId &&
              !loadingApprovedReports &&
              approvedReports.length === 0 && (
                <p className="mt-2 text-sm text-amber-400">
                  No eligible approved reports found.
                  Review and export approved test cases first.
                </p>
              )}
          </div>
        </div>

        {selectedReport && (
          <div className="mt-5 rounded-lg border border-green-500/20 bg-green-500/5 p-4">
            <div className="flex items-center gap-2 text-green-400">
              <ShieldCheck size={20} />

              <span className="font-semibold">
                {selectedReport.total_test_cases} approved
                test cases ready for execution
              </span>
            </div>

            <p className="mt-2 break-all text-sm">
              Reviewed by: {selectedReport.reviewed_by}
            </p>

            <p className="mt-1 break-all text-xs text-app-text-secondary">
              {selectedReport.base_url}
            </p>
          </div>
        )}

        <div className="mt-5 flex flex-wrap items-center gap-4">

          <label className="flex cursor-pointer items-center gap-2 text-sm">
            <input
              type="checkbox"
              checked={headless}
              disabled={executing}
              onChange={(event) =>
                setHeadless(event.target.checked)
              }
            />

            Headless execution
          </label>

          <button
            disabled={!projectId || executing || loadingApprovedReports}
            onClick={() => {
              setReviewId("");
              loadApprovedReports(projectId);
            }}
            className="flex items-center gap-2 rounded-lg border border-app-border px-4 py-2 text-sm disabled:opacity-40"
          >
            <RefreshCw size={15} />
            Refresh Reports
          </button>

          <button
            disabled={
              !selectedReport ||
              executing ||
              loadingApprovedReports
            }
            onClick={handleExecute}
            className="ml-auto flex items-center gap-2 rounded-lg bg-purple-600 px-5 py-3 font-semibold text-white hover:bg-purple-700 disabled:cursor-not-allowed disabled:opacity-40"
          >
            {executing ? (
              <Loader2
                size={18}
                className="animate-spin"
              />
            ) : (
              <Play size={18} />
            )}

            {executing
              ? "Executing..."
              : "Execute Test Cases"}
          </button>
        </div>
      </section>

      {/* Execution progress */}

      {executing && (
        <section className={panel}>
          <div className="flex items-center gap-4">
            <Loader2
              size={32}
              className="animate-spin text-purple-400"
            />

            <div>
              <h3 className="font-semibold">
                Playwright execution in progress
              </h3>

              <p className="mt-1 text-sm text-app-text-secondary">
                Elapsed time: {elapsed} seconds.
                Please keep this page open.
              </p>
            </div>
          </div>

          <div className="mt-5 h-2 animate-pulse rounded-full bg-purple-600/50" />
        </section>
      )}

      {loadingReport && (
        <p className="flex items-center gap-2 text-sm">
          <Loader2 size={16} className="animate-spin" />
          Loading execution report...
        </p>
      )}

      {/* Result statistics */}

      {executionResult && (
        <>
          <section className="grid grid-cols-2 gap-4 xl:grid-cols-4">

            <StatCard
              label="Total Executed"
              value={summary.total_test_cases ?? 0}
              icon={Play}
              color="text-purple-400"
            />

            <StatCard
              label="Passed"
              value={summary.passed ?? 0}
              icon={CheckCircle}
              color="text-green-400"
            />

            <StatCard
              label="Failed"
              value={summary.failed ?? 0}
              icon={XCircle}
              color="text-red-400"
            />

            <StatCard
              label="Errors"
              value={summary.errors ?? 0}
              icon={AlertTriangle}
              color="text-amber-400"
            />
          </section>

          <section className={panel}>

            <div className="flex items-center justify-between">
              <h2 className="font-semibold">
                Pass Percentage
              </h2>

              <span className="text-xl font-bold text-green-400">
                {passPercentage}%
              </span>
            </div>

            <div className="mt-4 h-3 overflow-hidden rounded-full bg-gray-700">
              <div
                className="h-full rounded-full bg-green-500 transition-all"
                style={{ width: `${passPercentage}%` }}
              />
            </div>

            <div className="mt-5 flex flex-wrap gap-5 text-sm">

              <span className="flex items-center gap-2">
                <Clock size={16} />
                {summary.total_duration_seconds ?? 0}s
              </span>

              <span>
                Status: {executionResult.execution_status}
              </span>

              <span>
                Database:{" "}
                {executionResult.database?.status ||
                  "Not recorded"}
              </span>
            </div>

            <p className="mt-3 break-all text-xs text-app-text-secondary">
              Execution ID: {executionResult.execution_id}
            </p>
          </section>

          {/* Test result table */}

          <section className={panel}>

            <div className="mb-5 flex flex-wrap items-center justify-between gap-3">
              <h2 className="text-lg font-semibold">
                Test Execution Results
              </h2>

              <select
                className="rounded-lg border border-app-border bg-app-bg p-2"
                value={statusFilter}
                onChange={(event) =>
                  setStatusFilter(event.target.value)
                }
              >
                <option value="ALL">All Results</option>
                <option value="PASS">Passed</option>
                <option value="FAIL">Failed</option>
                <option value="ERROR">Errors</option>
                <option value="NOT_EXECUTED">
                  Not Executed
                </option>
              </select>
            </div>

            <div className="overflow-x-auto">

              <table className="w-full text-left text-sm">

                <thead className="border-b border-app-border text-app-text-secondary">
                  <tr>
                    {[
                      "Test Case",
                      "Scenario",
                      "Priority",
                      "Status",
                      "Duration",
                      "Evidence",
                    ].map((heading) => (
                      <th
                        key={heading}
                        className="px-3 py-3"
                      >
                        {heading}
                      </th>
                    ))}
                  </tr>
                </thead>

                <tbody>
                  {filteredResults.map((result) => (
                    <tr
                      key={result.resultIndex}
                      className="border-b border-app-border align-top"
                    >
                      <td className="px-3 py-4 font-medium">
                        {result.test_case_id}
                      </td>

                      <td className="min-w-60 px-3 py-4">

                        <p>{result.scenario}</p>

                        <details className="mt-2 text-xs">
                          <summary className="cursor-pointer text-purple-400">
                            View result details
                          </summary>

                          <div className="mt-3 space-y-3 break-words">

                            <p>
                              <strong>Expected:</strong>{" "}
                              {result.expected_result}
                            </p>

                            <p>
                              <strong>Actual:</strong>{" "}
                              {result.actual_result}
                            </p>

                            {result.failed_action && (
                              <p>
                                <strong>Failed action:</strong>{" "}
                                {result.failed_action}
                              </p>
                            )}

                            {result.error && (
                              <p className="text-red-400">
                                {result.error}
                              </p>
                            )}

                            {result.evidence_error && (
                              <p className="text-amber-400">
                                {result.evidence_error}
                              </p>
                            )}
                          </div>
                        </details>
                      </td>

                      <td className="px-3 py-4">
                        {result.priority}
                      </td>

                      <td className="px-3 py-4">
                        <StatusBadge status={result.status} />
                      </td>

                      <td className="whitespace-nowrap px-3 py-4">
                        {result.duration_seconds ?? 0}s
                      </td>

                      <td className="px-3 py-4">
                        {result.screenshot_path ? (
                          <button
                            onClick={() =>
                              openScreenshot(result)
                            }
                            className="flex items-center gap-2 text-purple-400"
                          >
                            <Image size={16} />
                            View
                          </button>
                        ) : (
                          <span className="text-xs text-gray-500">
                            Unavailable
                          </span>
                        )}
                      </td>
                    </tr>
                  ))}
                </tbody>
              </table>

              {filteredResults.length === 0 && (
                <p className="py-8 text-center text-sm text-app-text-secondary">
                  No matching execution results.
                </p>
              )}
            </div>
          </section>

          {/* Generated report locations */}

          <section className={panel}>
            <h2 className="mb-3 font-semibold">
              Generated Reports
            </h2>

            <div className="space-y-2 break-all text-sm">
              <p>JSON: {executionResult.json_report || "Unavailable"}</p>
              <p>CSV: {executionResult.csv_report || "Unavailable"}</p>
            </div>
          </section>
        </>
      )}

      {/* Execution history */}

      <section className={panel}>

        <div className="mb-5 flex items-center justify-between">

          <h2 className="flex items-center gap-2 text-lg font-semibold">
            <History size={20} />
            Execution History
          </h2>

          <button
            disabled={loadingHistory || executing}
            onClick={loadExecutionReports}
            className="flex items-center gap-2 text-sm text-purple-400"
          >
            <RefreshCw
              size={16}
              className={loadingHistory ? "animate-spin" : ""}
            />

            Refresh
          </button>
        </div>

        <div className="space-y-3">

          {executionReports.map((report) => (
            <div
              key={report.execution_id}
              className="flex flex-wrap items-center justify-between gap-4 rounded-lg border border-app-border p-4"
            >
              <div className="min-w-0 flex-1">
                <p className="font-medium">
                  {report.application_name || "Execution Report"}
                </p>

                <p className="mt-1 break-all text-xs text-app-text-secondary">
                  {report.execution_id}
                </p>

                <p className="mt-1 text-xs text-app-text-secondary">
                  {report.execution_date}
                </p>

                <div className="mt-2 flex flex-wrap gap-3 text-xs">
                  <span className="text-green-400">
                    {report.summary?.passed ?? 0} Passed
                  </span>

                  <span className="text-red-400">
                    {report.summary?.failed ?? 0} Failed
                  </span>

                  <span className="text-amber-400">
                    {report.summary?.errors ?? 0} Errors
                  </span>
                </div>
              </div>

              <button
                disabled={executing || loadingReport}
                onClick={() => {
                  setStatusFilter("ALL");
                  setScreenshot(null);
                  loadExecutionReport(report.execution_id);
                }}
                className="rounded-lg border border-purple-500/30 px-4 py-2 text-sm text-purple-400 disabled:opacity-40"
              >
                View Report
              </button>
            </div>
          ))}

          {!loadingHistory && executionReports.length === 0 && (
            <p className="py-5 text-center text-sm text-app-text-secondary">
              No execution reports found.
            </p>
          )}
        </div>
      </section>

      {/* Screenshot evidence modal */}

      {screenshot && (
        <div
          className="fixed inset-0 z-50 flex items-center justify-center bg-black/80 p-5"
          role="dialog"
          aria-modal="true"
          aria-label="Screenshot evidence"
          onClick={() => setScreenshot(null)}
        >
          <div
            className="max-h-[90vh] w-full max-w-5xl overflow-auto rounded-xl border border-app-border bg-app-panel p-5"
            onClick={(event) => event.stopPropagation()}
          >
            <div className="mb-4 flex items-center justify-between">

              <h3 className="font-semibold">
                Screenshot Evidence – {screenshot.title}
              </h3>

              <button
                aria-label="Close screenshot"
                onClick={() => setScreenshot(null)}
              >
                <X size={22} />
              </button>
            </div>

            {imageError ? (
              <p className="p-8 text-center text-red-400">
                Unable to load screenshot evidence.
              </p>
            ) : (
              <img
                src={screenshot.url}
                alt={`Execution evidence for ${screenshot.title}`}
                className="w-full rounded-lg"
                onError={() => setImageError(true)}
              />
            )}
          </div>
        </div>
      )}
    </div>
  );
}
