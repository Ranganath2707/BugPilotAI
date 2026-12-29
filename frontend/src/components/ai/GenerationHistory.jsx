
import { useState } from 'react'

import {
  History,
  RefreshCw,
  Database,
  ClipboardList,
  ChartPie,
  Sparkles,
  AlertCircle,
  LoaderCircle,
  ShieldCheck
} from 'lucide-react'


const formatDate = (value) => {

  if (!value) return 'Unknown date'

  const date = new Date(value)

  return Number.isNaN(date.getTime())
    ? 'Unknown date'
    : date.toLocaleString('en-IN')
}


const emptySelection = {
  scenarioGenerationId: '',
  testDataGenerationId: '',
  testCaseGenerationId: '',
  coverageId: ''
}


function HistoryMetric({ label, value, icon: Icon }) {

  return (
    <div className="rounded-xl border border-border bg-app-bg p-4">

      <div className="flex items-center justify-between gap-2">

        <span className="text-sm text-text-secondary">
          {label}
        </span>

        <Icon
          size={18}
          className="text-brand-light"
        />

      </div>

      <p className="mt-2 text-2xl font-bold text-text-primary">
        {value}
      </p>

    </div>
  )
}


function ReportSelect({
  label,
  value,
  reports,
  onChange,
  disabled,
  placeholder,
  itemLabel
}) {

  return (
    <label className="block space-y-2">

      <span className="text-sm font-medium text-text-primary">
        {label}
      </span>

      <select
        value={value}
        disabled={disabled}
        onChange={(event) => onChange(event.target.value)}
        className="w-full rounded-lg border border-border bg-app-bg px-3 py-3 text-sm text-text-primary outline-none focus:border-brand disabled:cursor-not-allowed disabled:opacity-50"
      >

        <option value="">
          {placeholder}
        </option>

        {reports.map((report) => (

          <option
            key={report.generation_id}
            value={report.generation_id}
          >

            {report.application_name || 'Unknown application'}
            {' | '}
            {report.item_count} {itemLabel}
            {' | '}
            {formatDate(report.generated_at)}

          </option>

        ))}

      </select>

    </label>
  )
}


export default function GenerationHistory({
  history = null,
  loading = false,
  restoring = false,
  historyError = null,
  restoreError = null,
  onRefresh,
  onRestore,
  disabled = false
}) {

  const [selection, setSelection] =
    useState(emptySelection)

  const scenarios = history?.scenarios || []
  const testData = history?.test_data || []
  const testCases = history?.test_cases || []
  const coverage = history?.coverage || []

  const selectedScenario = scenarios.find(
    (report) =>
      report.generation_id ===
      selection.scenarioGenerationId
  )

  const compatibleTestData = selectedScenario
    ? testData.filter(
        (report) =>
          report.source_scan_id ===
          selectedScenario.source_scan_id
      )
    : []

  const compatibleTestCases = selectedScenario
    ? testCases.filter(
        (report) =>
          report.source_scan_id ===
            selectedScenario.source_scan_id &&
          report.source_scenario_generation_id ===
            selectedScenario.generation_id
      )
    : []

  const selectedTestData = compatibleTestData.find(
    (report) =>
      report.generation_id ===
      selection.testDataGenerationId
  )

  const selectedTestCase = compatibleTestCases.find(
    (report) =>
      report.generation_id ===
      selection.testCaseGenerationId
  )

  const compatibleCoverage = selectedTestCase
    ? coverage.filter(
        (report) =>
          report.source_scenario_generation_id ===
            selectedScenario?.generation_id &&
          report.source_test_case_generation_id ===
            selectedTestCase.generation_id
      )
    : []

  const selectedCoverage = compatibleCoverage.find(
    (report) =>
      report.generation_id === selection.coverageId
  )

  const busy = disabled || loading || restoring

  const relationshipValid = Boolean(
    selectedScenario &&
    (
      !selection.testDataGenerationId ||
      selectedTestData
    ) &&
    (
      !selection.testCaseGenerationId ||
      selectedTestCase
    ) &&
    (
      !selection.coverageId ||
      selectedCoverage
    ) &&
    (
      !selectedTestCase?.source_test_data_generation_id ||
      selectedTestCase.source_test_data_generation_id ===
        selection.testDataGenerationId
    )
  )

  const handleScenarioChange = (generationId) => {

    setSelection({
      ...emptySelection,
      scenarioGenerationId: generationId
    })

  }

  const handleTestDataChange = (generationId) => {

    setSelection((previous) => ({
      ...previous,
      testDataGenerationId: generationId,
      testCaseGenerationId: '',
      coverageId: ''
    }))

  }

  const handleTestCaseChange = (generationId) => {

    setSelection((previous) => ({
      ...previous,
      testCaseGenerationId: generationId,
      coverageId: ''
    }))

  }

  const handleCoverageChange = (coverageId) => {

    setSelection((previous) => ({
      ...previous,
      coverageId
    }))

  }

  const handleRestore = async () => {

    if (!relationshipValid || busy) return

    await onRestore?.({
      scenarioGenerationId:
        selection.scenarioGenerationId,

      testDataGenerationId:
        selection.testDataGenerationId || null,

      testCaseGenerationId:
        selection.testCaseGenerationId || null,

      coverageId:
        selection.coverageId || null
    })

  }

  return (

    <section className="space-y-5 rounded-2xl border border-border bg-panel p-5">

      {/* Header */}

      <div className="flex flex-wrap items-center justify-between gap-3">

        <div className="flex items-center gap-3">

          <div className="rounded-xl bg-brand/15 p-3">

            <History
              size={23}
              className="text-brand-light"
            />

          </div>

          <div>

            <h2 className="text-lg font-semibold text-text-primary">
              Generation History
            </h2>

            <p className="text-sm text-text-secondary">
              Recover previously generated testing artifacts.
            </p>

          </div>

        </div>

        <button
          type="button"
          disabled={busy}
          onClick={onRefresh}
          className="flex items-center gap-2 rounded-lg border border-border px-3 py-2 text-sm text-text-secondary hover:bg-panel-hover disabled:opacity-50"
        >

          <RefreshCw
            size={16}
            className={loading ? 'animate-spin' : ''}
          />

          Refresh

        </button>

      </div>


      {/* Error messages */}

      {(historyError || restoreError) && (

        <div className="flex items-start gap-3 rounded-xl border border-danger/30 bg-danger/10 p-3 text-sm text-danger">

          <AlertCircle
            size={19}
            className="shrink-0"
          />

          <span>
            {restoreError || historyError}
          </span>

        </div>

      )}


      {/* Loading */}

      {loading ? (

        <div className="flex items-center justify-center gap-3 py-8 text-text-secondary">

          <LoaderCircle
            size={22}
            className="animate-spin text-brand-light"
          />

          Loading generation history...

        </div>

      ) : (

        <>

          {/* Summary metrics */}

          <div className="grid grid-cols-2 gap-3 xl:grid-cols-4">

            <HistoryMetric
              label="Scenario Reports"
              value={scenarios.length}
              icon={Sparkles}
            />

            <HistoryMetric
              label="Test Data Reports"
              value={testData.length}
              icon={Database}
            />

            <HistoryMetric
              label="Test Case Reports"
              value={testCases.length}
              icon={ClipboardList}
            />

            <HistoryMetric
              label="Coverage Reports"
              value={coverage.length}
              icon={ChartPie}
            />

          </div>


          {/* Empty history */}

          {scenarios.length === 0 ? (

            <div className="rounded-xl border border-dashed border-border p-6 text-center text-sm text-text-secondary">

              No saved scenario generations found.

            </div>

          ) : (

            <>

              {/* Report selectors */}

              <div className="grid grid-cols-1 gap-4 lg:grid-cols-2">

                <ReportSelect
                  label="Scenario Generation"
                  value={selection.scenarioGenerationId}
                  reports={scenarios}
                  onChange={handleScenarioChange}
                  disabled={busy}
                  placeholder="Select scenario generation"
                  itemLabel="scenarios"
                />

                <ReportSelect
                  label="Test Data Generation"
                  value={selection.testDataGenerationId}
                  reports={compatibleTestData}
                  onChange={handleTestDataChange}
                  disabled={busy || !selectedScenario}
                  placeholder="None selected"
                  itemLabel="candidates"
                />

                <ReportSelect
                  label="Test Case Generation"
                  value={selection.testCaseGenerationId}
                  reports={compatibleTestCases}
                  onChange={handleTestCaseChange}
                  disabled={busy || !selectedScenario}
                  placeholder="None selected"
                  itemLabel="test cases"
                />

                <ReportSelect
                  label="Coverage Report"
                  value={selection.coverageId}
                  reports={compatibleCoverage}
                  onChange={handleCoverageChange}
                  disabled={busy || !selectedTestCase}
                  placeholder="None selected"
                  itemLabel="covered scenarios"
                />

              </div>


              {/* Selected generation information */}

              {selectedScenario && (

                <div className="space-y-3 rounded-xl border border-border bg-app-bg p-4">

                  <div className="flex items-center gap-2">

                    <ShieldCheck
                      size={19}
                      className="text-brand-light"
                    />

                    <h3 className="font-medium text-text-primary">
                      Selected Generation
                    </h3>

                  </div>

                  <p className="text-sm text-text-secondary">
                    Application: {selectedScenario.application_name}
                  </p>

                  <p className="break-all text-xs text-text-secondary">
                    Generation ID: {selectedScenario.generation_id}
                  </p>

                  <p className="break-all text-xs text-text-secondary">
                    Scan ID: {selectedScenario.source_scan_id}
                  </p>

                  <p className="text-sm text-text-secondary">
                    Generated: {formatDate(selectedScenario.generated_at)}
                  </p>

                  {relationshipValid ? (

                    <p className="text-sm text-success">
                      Selected report relationships are compatible.
                    </p>

                  ) : (

                    <p className="text-sm text-warning">
                      Select compatible reports before restoring.
                    </p>

                  )}

                </div>

              )}


              {/* Restore information */}

              <div className="rounded-xl border border-warning/20 bg-warning/5 p-3 text-xs text-text-secondary">

                Saved reports are retrieved without generating new
                AI content. Project association, requirements and
                AI permission must be verified separately.

              </div>


              {/* Restore button */}

              <button
                type="button"
                disabled={
                  busy ||
                  !relationshipValid ||
                  !onRestore
                }
                onClick={handleRestore}
                className="flex w-full items-center justify-center gap-2 rounded-xl bg-brand px-4 py-3 font-medium text-white transition-colors hover:bg-brand-dark disabled:cursor-not-allowed disabled:opacity-50"
              >

                {restoring ? (

                  <LoaderCircle
                    size={19}
                    className="animate-spin"
                  />

                ) : (

                  <History size={19} />

                )}

                {restoring
                  ? 'Restoring Workspace...'
                  : 'Restore Workspace'}

              </button>

            </>

          )}

        </>

      )}

    </section>

  )

}
