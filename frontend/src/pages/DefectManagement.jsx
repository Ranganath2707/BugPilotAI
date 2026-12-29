
import { useState } from "react";
import {
  Bug,
  Search,
  RefreshCw,
  Clock,
  CheckCircle,
  XCircle,
  AlertTriangle,
  X,
  Loader2,
  Sparkles,
  Database,
  Image,
} from "lucide-react";

import { useProjects } from "../hooks/useProjects";
import { useDefects } from "../hooks/useDefects";
import DefectGeneration from "../components/defects/DefectGeneration";
import executionService from "../services/executionService";

const panel =
  "rounded-xl border border-app-border bg-app-panel p-5";

const field =
  "w-full rounded-lg border border-app-border bg-app-bg p-3 text-app-text-primary";

const button =
  "rounded-lg bg-purple-600 px-4 py-2 text-sm font-medium text-white hover:bg-purple-700 disabled:opacity-40 disabled:cursor-not-allowed";

const statuses = [
  "PENDING_REVIEW",
  "NEW",
  "ASSIGNED",
  "IN_PROGRESS",
  "FIXED",
  "RETEST",
  "REOPENED",
  "CLOSED",
  "REJECTED",
];

const transitions = {
  ASSIGNED: ["IN_PROGRESS"],
  IN_PROGRESS: ["FIXED"],
  FIXED: ["RETEST"],
  RETEST: ["CLOSED", "REOPENED"],
  REOPENED: ["IN_PROGRESS"],
};

function StatusBadge({ status }) {
  const colors = {
    PENDING_REVIEW: "bg-amber-500/10 text-amber-400",
    NEW: "bg-blue-500/10 text-blue-400",
    ASSIGNED: "bg-indigo-500/10 text-indigo-400",
    IN_PROGRESS: "bg-orange-500/10 text-orange-400",
    FIXED: "bg-teal-500/10 text-teal-400",
    RETEST: "bg-purple-500/10 text-purple-400",
    REOPENED: "bg-red-500/10 text-red-400",
    CLOSED: "bg-green-500/10 text-green-400",
    REJECTED: "bg-gray-500/10 text-gray-400",
  };

  return (
    <span
      className={`inline-block rounded-full px-3 py-1 text-xs font-medium ${
        colors[status] || "bg-gray-500/10 text-gray-400"
      }`}
    >
      {status?.replaceAll("_", " ") || "UNKNOWN"}
    </span>
  );
}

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
        {value ?? "—"}
      </p>
    </div>
  );
}

function Distribution({ title, values = {} }) {
  const total = Object.values(values).reduce(
    (sum, count) => sum + Number(count),
    0
  );

  return (
    <div className={panel}>
      <h3 className="mb-4 font-semibold">{title}</h3>

      <div className="space-y-4">
        {Object.entries(values).map(([name, count]) => (
          <div key={name}>
            <div className="mb-2 flex justify-between text-sm">
              <span>{name.replaceAll("_", " ")}</span>
              <span>{count}</span>
            </div>

            <div className="h-2 overflow-hidden rounded-full bg-gray-700">
              <div
                className="h-full rounded-full bg-purple-500"
                style={{
                  width: `${total ? (count / total) * 100 : 0}%`,
                }}
              />
            </div>
          </div>
        ))}

        {!total && (
          <p className="text-sm text-app-text-secondary">
            No records available.
          </p>
        )}
      </div>
    </div>
  );
}

function DetailField({ label, value }) {
  if (value == null || value === "") return null;

  return (
    <div>
      <p className="mb-1 text-xs font-semibold text-app-text-secondary">
        {label}
      </p>

      <div className="whitespace-pre-wrap break-words text-sm">
        {Array.isArray(value) ? (
          value.length ? (
            <ol className="list-decimal space-y-1 pl-5">
              {value.map((item, index) => (
                <li key={index}>
                  {typeof item === "object"
                    ? JSON.stringify(item)
                    : String(item)}
                </li>
              ))}
            </ol>
          ) : (
            "Not recorded"
          )
        ) : (
          typeof value === "object"
            ? JSON.stringify(value, null, 2)
            : String(value)
        )}
      </div>
    </div>
  );
}

function DefectDetails({
  defect,
  history,
  busy,
  onClose,
  onReview,
  onAssign,
  onUpdate,
}) {
  const [actor, setActor] = useState("");
  const [comments, setComments] = useState("");
  const [developer, setDeveloper] = useState("");
  const [newStatus, setNewStatus] = useState("");
  const [validation, setValidation] = useState("");
  const [screenshotUrl, setScreenshotUrl] = useState("");
  const [loadingEvidence, setLoadingEvidence] = useState(false);
  const [evidenceError, setEvidenceError] = useState("");

  const availableTransitions =
    transitions[defect.status] || [];

  const canApprove =
    defect.issue_type === "POTENTIAL_APPLICATION_DEFECT";

  function validateActor() {
    if (!actor.trim()) {
      setValidation("Enter your name.");
      return false;
    }

    setValidation("");
    return true;
  }

  async function handleReview(decision) {
    if (!validateActor()) return;

    if (!comments.trim()) {
      setValidation("Enter review comments.");
      return;
    }

    if (decision === "APPROVE" && !canApprove) {
      setValidation(
        "Only potential application defects can be approved."
      );
      return;
    }

    if (!window.confirm(`${decision} this defect?`)) {
      return;
    }

    await onReview(
      defect.defect_id,
      decision,
      actor,
      comments
    );
  }

  async function handleAssign() {
    if (!validateActor()) return;

    if (!developer.trim()) {
      setValidation("Enter the developer name.");
      return;
    }

    if (!window.confirm("Assign this defect?")) return;

    await onAssign(
      defect.defect_id,
      developer,
      actor
    );
  }

  async function handleUpdate() {
    if (!validateActor()) return;

    if (!availableTransitions.includes(newStatus)) {
      setValidation("Select a valid next status.");
      return;
    }

    if (!comments.trim()) {
      setValidation("Enter status change comments.");
      return;
    }

    if (!window.confirm(`Change status to ${newStatus}?`)) {
      return;
    }

    await onUpdate(
      defect.defect_id,
      newStatus,
      actor,
      comments
    );
  }

  async function viewScreenshot() {
    setEvidenceError("");
    setScreenshotUrl("");
    setLoadingEvidence(true);

    try {
      if (!defect.source_execution_id) {
        throw new Error(
          "Legacy defect has no linked execution report."
        );
      }

      const report =
        await executionService.getExecutionReport(
          defect.source_execution_id
        );

      const results = report.test_results || [];

      const caseId =
        defect.external_test_case_id ||
        defect.test_case_id;

      const matches = results
        .map((result, index) => ({ result, index }))
        .filter(
          ({ result }) =>
            result.test_case_id === caseId &&
            result.screenshot_path
        );

      if (matches.length !== 1) {
        throw new Error(
          "Matching screenshot evidence is unavailable or ambiguous."
        );
      }

      setScreenshotUrl(
        executionService.getScreenshotUrl(
          defect.source_execution_id,
          matches[0].index
        )
      );
    } catch (error) {
      setEvidenceError(
        error.message || "Unable to load evidence."
      );
    } finally {
      setLoadingEvidence(false);
    }
  }

  return (
    <section className={panel}>
      <div className="mb-5 flex items-start justify-between gap-4">
        <div>
          <p className="mb-2 text-xs text-purple-400">
            {defect.defect_id}
          </p>

          <h2 className="text-lg font-bold">
            {defect.title}
          </h2>
        </div>

        <button
          onClick={onClose}
          disabled={busy}
          aria-label="Close defect details"
        >
          <X size={22} />
        </button>
      </div>

      <div className="mb-5 flex flex-wrap gap-3">
        <StatusBadge status={defect.status} />

        <span className="text-sm text-amber-400">
          Severity: {defect.severity}
        </span>

        <span className="text-sm text-purple-400">
          Priority: {defect.priority}
        </span>
      </div>

      <div className="grid gap-5 md:grid-cols-2">
        <DetailField label="Issue Type" value={defect.issue_type} />

        <DetailField label="Test Case" value={defect.test_case_id} />

        <DetailField label="Module" value={defect.module} />

        <DetailField
          label="Assigned Developer"
          value={defect.assigned_to || "Unassigned"}
        />

        <DetailField label="Description" value={defect.description} />

        <DetailField label="Preconditions" value={defect.preconditions} />

        <DetailField
          label="Steps to Reproduce"
          value={defect.steps_to_reproduce}
        />

        <DetailField label="Expected Result" value={defect.expected_result} />

        <DetailField label="Actual Result" value={defect.actual_result} />

        <DetailField label="Failure Category" value={defect.failure_category} />

        <DetailField label="Failed Step" value={defect.failed_step} />

        <DetailField label="Failed Action" value={defect.failed_action} />

        <DetailField label="Error Message" value={defect.error_message} />

        <DetailField
          label="Possible Root Cause — AI Suggestion"
          value={defect.possible_root_cause}
        />

        <DetailField label="AI Reasoning" value={defect.reasoning} />

        <DetailField
          label="Recommendation"
          value={defect.recommendation}
        />

        <DetailField
          label="Missing Information"
          value={defect.missing_information}
        />

        <DetailField label="Reviewed By" value={defect.reviewed_by} />

        <DetailField
          label="Review Comments"
          value={defect.review_comments}
        />

        <DetailField label="Created At" value={defect.created_at} />
      </div>

      {/* Evidence */}

      <div className="mt-6 space-y-3 rounded-lg border border-app-border p-4">
        <h3 className="flex items-center gap-2 font-semibold">
          <Image size={18} />
          Screenshot Evidence
        </h3>

        <DetailField
          label="Evidence ID"
          value={defect.evidence?.evidence_id}
        />

        <DetailField
          label="Evidence Status"
          value={
            defect.evidence?.evidence_status ||
            "Not available"
          }
        />

        <DetailField
          label="Integrity Verified"
          value={
            defect.evidence?.integrity_verified === true
              ? "Yes"
              : "Not verified"
          }
        />

        <DetailField
          label="Stored File"
          value={defect.evidence?.stored_path}
        />

        {defect.source_execution_id && (
          <button
            className={button}
            disabled={loadingEvidence}
            onClick={viewScreenshot}
          >
            {loadingEvidence
              ? "Loading..."
              : "View Execution Screenshot"}
          </button>
        )}

        {screenshotUrl && (
          <img
            src={screenshotUrl}
            alt="Execution screenshot evidence"
            className="w-full rounded-lg"
            onError={() => {
              setScreenshotUrl("");
              setEvidenceError("Screenshot file unavailable.");
            }}
          />
        )}

        {evidenceError && (
          <p className="text-sm text-red-400">
            {evidenceError}
          </p>
        )}
      </div>

      {/* Defect life-cycle actions */}

      <div className="mt-6 space-y-4 rounded-lg border border-app-border p-4">
        <h3 className="font-semibold">
          Defect Life-cycle Actions
        </h3>

        {validation && (
          <p className="text-sm text-red-400">{validation}</p>
        )}

        {busy && (
          <p className="flex items-center gap-2 text-purple-400">
            <Loader2 size={18} className="animate-spin" />
            Updating defect...
          </p>
        )}

        {!["CLOSED", "REJECTED"].includes(defect.status) && (
          <>
            <label className="block text-sm">
              Reviewer / Changed By
              <input
                className={`${field} mt-2`}
                value={actor}
                maxLength={100}
                disabled={busy}
                placeholder="Enter your name"
                onChange={(event) =>
                  setActor(event.target.value)
                }
              />
            </label>

            <label className="block text-sm">
              Comments
              <textarea
                className={`${field} mt-2 min-h-24`}
                value={comments}
                maxLength={2000}
                disabled={busy}
                onChange={(event) =>
                  setComments(event.target.value)
                }
              />
            </label>
          </>
        )}

        {defect.status === "PENDING_REVIEW" && (
          <>
            {!canApprove && (
              <p className="text-sm text-amber-400">
                This issue is not classified as a potential
                application defect. Investigate before
                treating it as an application bug.
              </p>
            )}

            <div className="flex flex-wrap gap-3">
              <button
                disabled={busy || !canApprove}
                onClick={() => handleReview("APPROVE")}
                className="rounded-lg bg-green-600 px-4 py-2 text-white disabled:opacity-40"
              >
                Approve Defect
              </button>

              <button
                disabled={busy}
                onClick={() => handleReview("REJECT")}
                className="rounded-lg bg-red-600 px-4 py-2 text-white disabled:opacity-40"
              >
                Reject Defect
              </button>
            </div>
          </>
        )}

        {["NEW", "REOPENED"].includes(defect.status) && (
          <div className="space-y-3">
            <label className="block text-sm">
              Developer Name
              <input
                className={`${field} mt-2`}
                value={developer}
                maxLength={100}
                disabled={busy}
                onChange={(event) =>
                  setDeveloper(event.target.value)
                }
              />
            </label>

            <button
              disabled={busy}
              className={button}
              onClick={handleAssign}
            >
              Assign Defect
            </button>
          </div>
        )}

        {availableTransitions.length > 0 && (
          <div className="space-y-3">
            <select
              className={field}
              value={newStatus}
              disabled={busy}
              onChange={(event) =>
                setNewStatus(event.target.value)
              }
            >
              <option value="">Select next status</option>

              {availableTransitions.map((status) => (
                <option key={status} value={status}>
                  {status.replaceAll("_", " ")}
                </option>
              ))}
            </select>

            <button
              className={button}
              disabled={busy || !newStatus}
              onClick={handleUpdate}
            >
              Update Status
            </button>
          </div>
        )}

        {["CLOSED", "REJECTED"].includes(defect.status) && (
          <p className="text-sm text-app-text-secondary">
            This defect is in a terminal state.
          </p>
        )}
      </div>

      {/* Audit history */}

      <div className="mt-6 space-y-3">
        <h3 className="font-semibold">
          Defect Audit History
        </h3>

        {(history?.history || []).map((record, index) => (
          <div
            key={record.id || index}
            className="space-y-2 rounded-lg border border-app-border bg-app-bg p-4"
          >
            <DetailField
              label="Action"
              value={record.action || record.action_type}
            />

            <DetailField
              label="Previous Status"
              value={record.old_status || record.previous_status}
            />

            <DetailField
              label="New Status"
              value={record.new_status}
            />

            <DetailField
              label="Changed By"
              value={record.changed_by}
            />

            <DetailField
              label="Comments"
              value={record.comments}
            />

            <DetailField
              label="Date"
              value={record.changed_at || record.created_at}
            />

            <details className="text-xs">
              <summary className="cursor-pointer text-purple-400">
                Full audit record
              </summary>

              <pre className="mt-2 overflow-auto">
                {JSON.stringify(record, null, 2)}
              </pre>
            </details>
          </div>
        ))}

        {!history?.history?.length && (
          <p className="text-sm text-app-text-secondary">
            No audit history available.
          </p>
        )}
      </div>
    </section>
  );
}

export default function DefectManagement() {
  const { projects } = useProjects();

  const {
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
  } = useDefects();

  const [activeTab, setActiveTab] = useState("repository");

  const busy = Boolean(activeOperation);

  const distribution =
    statistics?.status_distribution || {};

  const openCount = [
    "NEW",
    "ASSIGNED",
    "IN_PROGRESS",
    "FIXED",
    "RETEST",
    "REOPENED",
  ].reduce(
    (sum, status) => sum + (distribution[status] || 0),
    0
  );

  function handleImported(projectId) {
    resetFilters();

    updateFilters({
      project_id: String(projectId),
    });

    refresh();
    setActiveTab("repository");
  }

  return (
    <div className="space-y-6">
      <div>
        <div className="flex items-center gap-3">
          <Bug size={28} className="text-purple-400" />

          <h1 className="text-2xl font-bold">
            Defect Management
          </h1>
        </div>

        <p className="mt-2 text-sm text-app-text-secondary">
          Analyze failures, generate AI defect drafts and
          manage the complete defect life cycle.
        </p>
      </div>

      {error && (
        <div className="flex justify-between gap-3 rounded-lg border border-red-500/30 bg-red-500/10 p-4 text-red-400">
          <span>{error}</span>

          <button onClick={clearError} aria-label="Dismiss error">
            <X size={18} />
          </button>
        </div>
      )}

      {/* Dashboard tabs */}

      <div className="flex flex-wrap gap-3">
        {[
          {
            id: "repository",
            label: "Defect Repository",
            icon: Database,
          },
          {
            id: "generation",
            label: "AI Defect Generation",
            icon: Sparkles,
          },
        ].map(({ id, label, icon: Icon }) => (
          <button
            key={id}
            disabled={busy}
            onClick={() => setActiveTab(id)}
            className={`flex items-center gap-2 rounded-lg px-5 py-3 text-sm font-medium ${
              activeTab === id
                ? "bg-purple-600 text-white"
                : "border border-app-border bg-app-panel"
            }`}
          >
            <Icon size={18} />
            {label}
          </button>
        ))}
      </div>

      {/* Keep generation state when changing tabs */}

      <div className={activeTab === "generation" ? "" : "hidden"}>
        <DefectGeneration onImported={handleImported} />
      </div>

      {activeTab === "repository" && (
        <>
          <div className="grid grid-cols-2 gap-4 xl:grid-cols-5">
            <StatCard
              label="Total Defects"
              value={statistics?.total_defects}
              icon={Bug}
              color="text-purple-400"
            />

            <StatCard
              label="Pending Review"
              value={statistics ? distribution.PENDING_REVIEW || 0 : null}
              icon={Clock}
              color="text-amber-400"
            />

            <StatCard
              label="Open Defects"
              value={statistics ? openCount : null}
              icon={AlertTriangle}
              color="text-red-400"
            />

            <StatCard
              label="Closed"
              value={statistics ? distribution.CLOSED || 0 : null}
              icon={CheckCircle}
              color="text-green-400"
            />

            <StatCard
              label="Rejected"
              value={statistics ? distribution.REJECTED || 0 : null}
              icon={XCircle}
              color="text-gray-400"
            />
          </div>

          <div className="grid gap-4 md:grid-cols-3">
            <Distribution
              title="Severity Distribution"
              values={statistics?.severity_distribution}
            />

            <Distribution
              title="Priority Distribution"
              values={statistics?.priority_distribution}
            />

            <Distribution
              title="Issue Type Distribution"
              values={statistics?.issue_type_distribution}
            />
          </div>

          {/* Search and filters */}

          <section className={panel}>
            <div className="mb-5 flex flex-wrap justify-between gap-3">
              <h2 className="text-lg font-semibold">
                Defect Repository
              </h2>

              <button
                disabled={loading || busy}
                onClick={refresh}
                className="flex items-center gap-2 text-sm text-purple-400"
              >
                <RefreshCw
                  size={17}
                  className={loading ? "animate-spin" : ""}
                />
                Refresh
              </button>
            </div>

            <div className="grid gap-3 md:grid-cols-2 xl:grid-cols-4">
              <select
                className={field}
                disabled={busy}
                value={filters.project_id}
                onChange={(event) =>
                  updateFilters({
                    project_id: event.target.value,
                  })
                }
              >
                <option value="">All Projects</option>

                {(projects || []).map((project) => (
                  <option key={project.id} value={project.id}>
                    {project.name || project.project_name}
                  </option>
                ))}
              </select>

              <select
                className={field}
                disabled={busy}
                value={filters.status}
                onChange={(event) =>
                  updateFilters({
                    status: event.target.value,
                  })
                }
              >
                <option value="">All Statuses</option>

                {statuses.map((status) => (
                  <option key={status} value={status}>
                    {status.replaceAll("_", " ")}
                  </option>
                ))}
              </select>

              <select
                className={field}
                disabled={busy}
                value={filters.severity}
                onChange={(event) =>
                  updateFilters({
                    severity: event.target.value,
                  })
                }
              >
                <option value="">All Severities</option>

                {[
                  "Critical",
                  "Major",
                  "Minor",
                  "Trivial",
                  "Undetermined",
                ].map((value) => (
                  <option key={value}>{value}</option>
                ))}
              </select>

              <select
                className={field}
                disabled={busy}
                value={filters.priority}
                onChange={(event) =>
                  updateFilters({
                    priority: event.target.value,
                  })
                }
              >
                <option value="">All Priorities</option>

                {[
                  "High",
                  "Medium",
                  "Low",
                  "Undetermined",
                ].map((value) => (
                  <option key={value}>{value}</option>
                ))}
              </select>
            </div>

            <div className="mt-4 flex flex-wrap gap-3">
              <div className="relative min-w-48 flex-1">
                <Search
                  size={18}
                  className="absolute left-3 top-3.5 text-app-text-secondary"
                />

                <input
                  className={`${field} pl-10`}
                  value={filters.search}
                  disabled={busy}
                  placeholder="Search defect ID or title..."
                  onChange={(event) =>
                    updateFilters({
                      search: event.target.value,
                    })
                  }
                />
              </div>

              <button
                disabled={busy}
                onClick={resetFilters}
                className="rounded-lg border border-app-border px-4 text-sm"
              >
                Reset Filters
              </button>
            </div>

            <p className="my-4 text-sm text-app-text-secondary">
              {loading
                ? "Loading defect records..."
                : `${defects.length} matching records`}
            </p>

            {!loading && (
              <div className="overflow-x-auto">
                <table className="w-full text-left text-sm">
                  <thead className="border-b border-app-border text-app-text-secondary">
                    <tr>
                      {[
                        "Defect ID",
                        "Title",
                        "Severity",
                        "Priority",
                        "Status",
                        "Assigned To",
                        "Action",
                      ].map((heading) => (
                        <th key={heading} className="px-3 py-3">
                          {heading}
                        </th>
                      ))}
                    </tr>
                  </thead>

                  <tbody>
                    {defects.map((defect) => (
                      <tr
                        key={defect.defect_id}
                        className="border-b border-app-border"
                      >
                        <td className="whitespace-nowrap px-3 py-4 text-xs text-purple-400">
                          {defect.defect_id}
                        </td>

                        <td className="min-w-64 px-3 py-4">
                          <p>{defect.title}</p>

                          <p className="mt-1 text-xs text-app-text-secondary">
                            {defect.issue_type}
                          </p>
                        </td>

                        <td className="px-3 py-4">
                          {defect.severity}
                        </td>

                        <td className="px-3 py-4">
                          {defect.priority}
                        </td>

                        <td className="px-3 py-4">
                          <StatusBadge status={defect.status} />
                        </td>

                        <td className="px-3 py-4">
                          {defect.assigned_to || "Unassigned"}
                        </td>

                        <td className="px-3 py-4">
                          <button
                            disabled={busy || loadingDetails}
                            onClick={() =>
                              openDefect(defect.defect_id)
                            }
                            className="whitespace-nowrap text-purple-400"
                          >
                            View Details
                          </button>
                        </td>
                      </tr>
                    ))}
                  </tbody>
                </table>

                {!defects.length && (
                  <p className="py-8 text-center text-sm text-app-text-secondary">
                    No matching defects found.
                  </p>
                )}
              </div>
            )}
          </section>

          {loadingDetails && (
            <div className="flex items-center gap-2 text-purple-400">
              <Loader2 size={18} className="animate-spin" />
              Loading defect details...
            </div>
          )}

          {selectedDefect && (
            <DefectDetails
              key={`${selectedDefect.defect_id}:${selectedDefect.status}`}
              defect={selectedDefect}
              history={history}
              busy={busy}
              onClose={closeDefect}
              onReview={reviewDefect}
              onAssign={assignDefect}
              onUpdate={updateStatus}
            />
          )}
        </>
      )}
    </div>
  );
}
