
import { useEffect, useRef, useState } from "react";
import {
  Sparkles,
  CheckCircle,
  Circle,
  Loader2,
  Database,
  AlertTriangle,
} from "lucide-react";

import { useProjects } from "../../hooks/useProjects";
import defectService from "../../services/defectService";
import executionService from "../../services/executionService";

const field =
  "w-full rounded-lg border border-app-border bg-app-bg p-3 text-app-text-primary";

const button =
  "flex items-center justify-center gap-2 rounded-lg bg-purple-600 px-4 py-3 font-medium text-white hover:bg-purple-700 disabled:cursor-not-allowed disabled:opacity-40";

function getError(error) {
  const detail = error.response?.data?.detail;

  if (typeof detail === "string") return detail;

  if (Array.isArray(detail)) {
    return detail.map((item) => item.msg).join(", ");
  }

  return error.message || "Operation failed.";
}

export default function DefectGeneration({ onImported }) {
  const { projects } = useProjects();

  const [projectId, setProjectId] = useState("");
  const [executions, setExecutions] = useState([]);
  const [executionId, setExecutionId] = useState("");
  const [executionReport, setExecutionReport] = useState(null);

  const [requirements, setRequirements] = useState("");
  const [maxFailures, setMaxFailures] = useState(10);
  const [allowAI, setAllowAI] = useState(false);

  const [analysis, setAnalysis] = useState(null);
  const [generation, setGeneration] = useState(null);
  const [classification, setClassification] = useState(null);
  const [evidence, setEvidence] = useState(null);
  const [importResult, setImportResult] = useState(null);

  const [loading, setLoading] = useState(true);
  const [operation, setOperation] = useState("");
  const [error, setError] = useState("");

  const lock = useRef(false);

  const busy = Boolean(operation);

  const activeProjects = (projects || []).filter(
    (project) => project.status === "ACTIVE"
  );

  useEffect(() => {
    const controller = new AbortController();

    async function loadExecutions() {
      try {
        const result =
          await executionService.getExecutionReports(
            controller.signal
          );

        if (controller.signal.aborted) return;

        setExecutions(
          (result.reports || []).filter(
            (report) =>
              Number(report.summary?.failed || 0) +
              Number(report.summary?.errors || 0) > 0
          )
        );
      } catch (err) {
        if (!controller.signal.aborted) {
          setError(getError(err));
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

  function resetPipeline() {
    setAnalysis(null);
    setGeneration(null);
    setClassification(null);
    setEvidence(null);
    setImportResult(null);
    setAllowAI(false);
    setError("");
  }

  async function runOperation(name, callback) {
    if (lock.current) return;

    lock.current = true;
    setOperation(name);
    setError("");

    try {
      await callback();
    } catch (err) {
      setError(getError(err));
    } finally {
      lock.current = false;
      setOperation("");
    }
  }

  function verifySource(report) {
    if (report.source_execution_id !== executionId) {
      throw new Error("Execution source mismatch.");
    }
  }

  function handleProjectChange(value) {
    setProjectId(value);
    setExecutionId("");
    setExecutionReport(null);
    setRequirements("");
    resetPipeline();
  }

  async function selectExecution(value) {
    setExecutionId(value);
    setExecutionReport(null);
    resetPipeline();

    if (!value) return;

    await runOperation("LOADING EXECUTION", async () => {
      const report =
        await executionService.getExecutionReport(value);

      if (
        report.project_id != null &&
        Number(report.project_id) !== Number(projectId)
      ) {
        throw new Error(
          "This execution belongs to a different project."
        );
      }

      setExecutionReport(report);
    });
  }

  const ownershipVerified =
    executionReport?.project_id != null &&
    Number(executionReport.project_id) === Number(projectId);

  const failureCount = analysis?.failures?.length || 0;

  const stages = [
    {
      name: "Failure Analysis",
      result: analysis,
      id: analysis?.analysis_id,
    },
    {
      name: "AI Defect Generation",
      result: generation,
      id: generation?.generation_id,
    },
    {
      name: "Severity & Priority Classification",
      result: classification,
      id: classification?.classification_id,
    },
    {
      name: "Evidence Management",
      result: evidence,
      id: evidence?.evidence_report_id,
    },
    {
      name: "PostgreSQL Import",
      result: importResult,
      id: importResult?.evidence_report_id,
    },
  ];

  async function analyze() {
    await runOperation("ANALYZING FAILURES", async () => {
      const report =
        await defectService.analyzeFailures(executionId);

      verifySource(report);

      setAnalysis(report);
    });
  }

  async function generate() {
    if (!allowAI || !failureCount) return;

    await runOperation("GENERATING DEFECTS", async () => {
      const report = await defectService.generateDefects({
        analysisId: analysis.analysis_id,
        requirements: requirements.trim(),
        maxFailures,
        allowAI,
      });

      verifySource(report);

      if (!report.defects?.length) {
        throw new Error("No defect drafts were generated.");
      }

      setGeneration(report);
    });
  }

  async function classify() {
    await runOperation("CLASSIFYING DEFECTS", async () => {
      const report = await defectService.classifyDefects(
        generation.generation_id
      );

      verifySource(report);

      setClassification(report);
    });
  }

  async function attachEvidence() {
    await runOperation("PROCESSING EVIDENCE", async () => {
      const report = await defectService.manageEvidence(
        classification.classification_id
      );

      verifySource(report);

      setEvidence(report);
    });
  }

  async function saveDefects() {
    if (!ownershipVerified || !evidence || importResult) {
      return;
    }

    const confirmed = window.confirm(
      "Import these defect drafts into PostgreSQL for human review?"
    );

    if (!confirmed) return;

    await runOperation("SAVING TO DATABASE", async () => {
      const report = await defectService.importDefects(
        projectId,
        evidence.evidence_report_id
      );

      setImportResult(report);

      onImported?.(Number(projectId));
    });
  }

  const drafts =
    evidence?.defects ||
    classification?.defects ||
    generation?.defects ||
    [];

  return (
    <section className="space-y-5 rounded-xl border border-app-border bg-app-panel p-5">

      <div className="flex items-center gap-3">
        <Sparkles className="text-purple-400" size={24} />

        <div>
          <h2 className="text-lg font-semibold">
            AI Defect Generation
          </h2>

          <p className="text-sm text-app-text-secondary">
            Convert failed executions into reviewable defect drafts.
          </p>
        </div>
      </div>

      {error && (
        <div className="rounded-lg border border-red-500/30 bg-red-500/10 p-3 text-sm text-red-400">
          {error}
        </div>
      )}

      <div className="grid gap-4 md:grid-cols-2">

        <div>
          <label className="mb-2 block text-sm">
            Select Project
          </label>

          <select
            className={field}
            disabled={busy}
            value={projectId}
            onChange={(event) =>
              handleProjectChange(event.target.value)
            }
          >
            <option value="">Select project</option>

            {activeProjects.map((project) => (
              <option key={project.id} value={project.id}>
                {project.name || project.project_name}
              </option>
            ))}
          </select>
        </div>

        <div>
          <label className="mb-2 block text-sm">
            Failed Execution Report
          </label>

          <select
            className={field}
            disabled={busy || loading || !projectId}
            value={executionId}
            onChange={(event) =>
              selectExecution(event.target.value)
            }
          >
            <option value="">
              {loading
                ? "Loading reports..."
                : "Select failed execution"}
            </option>

            {executions.map((report) => (
              <option
                key={report.execution_id}
                value={report.execution_id}
              >
                {report.application_name || "Execution"} |
                {report.summary?.failed || 0} failed |
                {report.summary?.errors || 0} errors |
                {report.execution_id.slice(-8)}
              </option>
            ))}
          </select>
        </div>
      </div>

      {executionReport && (
        <div className="space-y-2 rounded-lg border border-app-border p-4 text-sm">

          <p className="break-all">
            Execution: {executionReport.execution_id}
          </p>

          <p className="text-red-400">
            Failed: {executionReport.summary?.failed || 0}
          </p>

          <p className="text-amber-400">
            Errors: {executionReport.summary?.errors || 0}
          </p>

          {!ownershipVerified && (
            <div className="flex gap-2 text-amber-400">
              <AlertTriangle size={18} />

              <p>
                Legacy report: project ownership is not
                recorded in the execution JSON. Analysis is
                available, but database import requires
                verified project ownership.
              </p>
            </div>
          )}
        </div>
      )}

      <div>
        <label className="mb-2 block text-sm">
          Application Requirements
        </label>

        <textarea
          className={`${field} min-h-28`}
          value={requirements}
          maxLength={10000}
          disabled={busy || Boolean(generation)}
          placeholder="Enter actual business rules and expected application behavior..."
          onChange={(event) =>
            setRequirements(event.target.value)
          }
        />
      </div>

      <div>
        <label className="mb-2 block text-sm">
          Maximum Failures to Analyze with AI
        </label>

        <input
          type="number"
          min={1}
          max={30}
          value={maxFailures}
          disabled={busy || Boolean(generation)}
          className={field}
          onChange={(event) =>
            setMaxFailures(
              Math.min(
                30,
                Math.max(1, Number(event.target.value) || 1)
              )
            )
          }
        />
      </div>

      <label className="flex items-start gap-3 text-sm">
        <input
          type="checkbox"
          checked={allowAI}
          disabled={busy || Boolean(generation)}
          onChange={(event) =>
            setAllowAI(event.target.checked)
          }
        />

        <span>
          I permit relevant failure information and
          application requirements to be sent to the
          configured AI provider for defect generation.
        </span>
      </label>

      <div className="space-y-3 rounded-lg border border-app-border p-4">

        {stages.map((stage, index) => (
          <div
            key={stage.name}
            className="flex items-center gap-3"
          >
            {stage.result ? (
              <CheckCircle
                size={20}
                className="text-green-400"
              />
            ) : (
              <Circle
                size={20}
                className="text-app-text-secondary"
              />
            )}

            <div className="min-w-0 flex-1">
              <p className="text-sm font-medium">
                {index + 1}. {stage.name}
              </p>

              {stage.id && (
                <p className="break-all text-xs text-app-text-secondary">
                  {stage.id}
                </p>
              )}
            </div>

            <span className="text-xs text-app-text-secondary">
              {stage.result ? "Completed" : "Pending"}
            </span>
          </div>
        ))}
      </div>

      {busy && (
        <div className="flex items-center gap-3 rounded-lg bg-purple-500/10 p-4 text-purple-400">
          <Loader2 className="animate-spin" size={20} />
          {operation}...
        </div>
      )}

      {analysis && (
        <div className="rounded-lg border border-app-border p-4">
          <p className="font-medium">
            {failureCount} failures identified
          </p>

          <div className="mt-3 space-y-2">

            {(analysis.failures || []).map((failure, index) => (
              <div
                key={failure.failure_id || index}
                className="rounded-lg bg-app-bg p-3 text-sm"
              >
                <p className="font-medium">
                  {failure.test_case_id}
                </p>

                <p className="text-amber-400">
                  {failure.failure_category ||
                    failure.category ||
                    "Failure detected"}
                </p>
              </div>
            ))}
          </div>
        </div>
      )}

      {drafts.length > 0 && (
        <div className="space-y-3">
          <h3 className="font-semibold">
            Generated Defect Drafts ({drafts.length})
          </h3>

          {drafts.map((defect, index) => (
            <div
              key={defect.defect_id || index}
              className="space-y-3 rounded-lg border border-app-border bg-app-bg p-4"
            >
              <p className="font-semibold">
                {defect.title}
              </p>

              <p className="text-xs text-app-text-secondary">
                {defect.defect_id}
              </p>

              <div className="flex flex-wrap gap-3 text-xs">
                <span className="text-amber-400">
                  Severity: {defect.severity}
                </span>

                <span className="text-purple-400">
                  Priority: {defect.priority}
                </span>

                <span>
                  {defect.issue_type}
                </span>
              </div>

              <p className="text-sm">
                {defect.description}
              </p>

              <details className="text-sm">
                <summary className="cursor-pointer text-purple-400">
                  View analysis details
                </summary>

                <div className="mt-3 space-y-3">
                  <p>
                    <strong>Expected:</strong>{" "}
                    {defect.expected_result}
                  </p>

                  <p>
                    <strong>Actual:</strong>{" "}
                    {defect.actual_result}
                  </p>

                  <p>
                    <strong>Possible cause:</strong>{" "}
                    {defect.possible_root_cause}
                  </p>

                  <p>
                    <strong>Recommendation:</strong>{" "}
                    {defect.recommendation}
                  </p>

                  <p>
                    <strong>Evidence:</strong>{" "}
                    {defect.evidence?.evidence_status ||
                      "Not verified"}
                  </p>
                </div>
              </details>

              <p className="text-xs text-amber-400">
                Requires human verification
              </p>
            </div>
          ))}
        </div>
      )}

      <div className="flex flex-wrap gap-3">

        {!analysis && (
          <button
            className={button}
            disabled={busy || !executionReport}
            onClick={analyze}
          >
            Analyze Failures
          </button>
        )}

        {analysis && !generation && (
          <button
            className={button}
            disabled={busy || !allowAI || !failureCount}
            onClick={generate}
          >
            <Sparkles size={18} />
            Generate AI Defects
          </button>
        )}

        {generation && !classification && (
          <button
            className={button}
            disabled={busy}
            onClick={classify}
          >
            Classify Defects
          </button>
        )}

        {classification && !evidence && (
          <button
            className={button}
            disabled={busy}
            onClick={attachEvidence}
          >
            Process Evidence
          </button>
        )}

        {evidence && !importResult && (
          <button
            className={button}
            disabled={busy || !ownershipVerified}
            onClick={saveDefects}
          >
            <Database size={18} />
            Save to PostgreSQL
          </button>
        )}

        {importResult && (
          <div className="w-full space-y-3 rounded-lg border border-green-500/30 bg-green-500/10 p-4">
            <p className="flex items-center gap-2 text-green-400">
              <CheckCircle size={20} />
              Defect import completed.
            </p>

            <pre className="overflow-auto text-xs">
              {JSON.stringify(
                importResult.import_result,
                null,
                2
              )}
            </pre>
          </div>
        )}
      </div>
    </section>
  );
}
