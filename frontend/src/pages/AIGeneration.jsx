
import { useState, useEffect } from 'react'
import {
  saveWorkspace,
  clearWorkspace,
} from '../utils/workspaceStorage'

import {
  Sparkles,
  Database,
  ClipboardCheck,
  ChartPie,
  AlertCircle,
  CheckCircle2,
  LoaderCircle,
  RefreshCw,
  ShieldCheck,
  ScanLine,
  X,
} from 'lucide-react'

import { toast } from 'sonner'

import { useProjects } from '../hooks/useProjects'
import { useScanner } from '../hooks/useScanner'
import { useAIGeneration } from '../hooks/useAIGeneration'
import { useGenerationHistory } from '../hooks/useGenerationHistory'
import { useWorkspaceRecovery } from '../hooks/useWorkspaceRecovery'


import GenerationHistory from '../components/ai/GenerationHistory'
import GenerationConfiguration from '../components/ai/GenerationConfiguration'
import RequirementsEditor from '../components/ai/RequirementsEditor'
import GenerationProgress from '../components/ai/GenerationProgress'
import ScenarioTable from '../components/ai/ScenarioTable'
import ScenarioDetails from '../components/ai/ScenarioDetails'
import TestDataPreview from '../components/ai/TestDataPreview'
import TestCasePreview from '../components/ai/TestCasePreview'
import CoverageSummary from '../components/ai/CoverageSummary'


const INITIAL_CONFIGURATION = {
  projectId: '',
  scanId: '',
  maxScenarios: 15,
  maxCases: 10,
  extraLocators: '',
  allowAI: false,
}


function AIGeneration() {

  // Workspace states

  const [configuration, setConfiguration] =
    useState(INITIAL_CONFIGURATION)

  const [requirements, setRequirements] =
    useState('')

  const [activeTab, setActiveTab] =
    useState('scenarios')

  const [selectedScenario, setSelectedScenario] =
    useState(null)

  const [restoredWorkspace, setRestoredWorkspace] =
    useState(false)

  const [restoringWorkspace, setRestoringWorkspace] =
    useState(false)
    const {
    savedWorkspace,
    recoveryStatus,
    recoveryError,
    startRecovery,
    completeRecovery,
    failRecovery,
    cancelRecovery,
  } = useWorkspaceRecovery()


  // Project management hook

  const {
    projects,
    loading: projectsLoading,
    error: projectsError,
    refresh: refreshProjects,
  } = useProjects()


  // Website scanner hook

  const {
    reports,
    historyLoading,
    historyError,
    refreshHistory,
  } = useScanner()


  // AI generation hook

  const {
    processedScan,
    scenarioResult,
    testDataResult,
    testCaseResult,
    coverageResult,
    activeOperation,
    error,
    busy: generationBusy,
    preprocessScan,
    generateScenarios,
    generateTestData,
    generateTestCases,
    analyzeCoverage,
    restoreWorkspace,
    
    resetGeneration,
    clearError,
  } = useAIGeneration()


  // Saved generation history hook

  const {
    history: generationHistory,
    loading: generationHistoryLoading,
    restoring: generationRestoring,
    historyError: generationHistoryError,
    restoreError,
    refreshHistory: refreshGenerationHistory,
    restoreGeneration,
  } = useGenerationHistory()


  // Combined operation state

  const busy =
    generationBusy ||
    generationRestoring ||
    restoringWorkspace


  // Selected project

  const selectedProject = projects.find(
    (project) =>
      String(project.id) ===
        String(configuration.projectId) &&
      project.status === 'ACTIVE'
  )


  // Selected website scan

  const selectedScan = reports.find(
    (report) =>
      report.scan_id === configuration.scanId &&
      report.website_url ===
        selectedProject?.website_url
  )


  // Scan readiness

  const scanReady = Boolean(
    selectedProject &&
    selectedScan &&
    processedScan &&
    processedScan.source_scan_id ===
      configuration.scanId
  )


  // Generation results

  const elements =
    processedScan?.elements || []

  const scenarios =
    scenarioResult?.test_scenarios || []

  const testCases =
    testCaseResult?.test_cases || []


  // Automatically recover saved workspace on page load

  useEffect(() => {

    if (
      recoveryStatus !== 'PENDING' ||
      !savedWorkspace ||
      projectsLoading ||
      historyLoading ||
      generationHistoryLoading ||
      busy
    ) return

    if (projectsError || historyError || generationHistoryError) {
      failRecovery(
        'Unable to load project or generation history.'
      )
      return
    }

    const project = projects.find(
      (item) =>
        String(item.id) ===
          String(savedWorkspace.projectId) &&
        item.status === 'ACTIVE'
    )

    if (!project) {
      failRecovery('Saved project is no longer available.')
      return
    }

    const scan = reports.find(
      (item) =>
        item.scan_id === savedWorkspace.scanId &&
        item.website_url === project.website_url
    )

    if (!scan) {
      failRecovery('Saved website scan is unavailable.')
      return
    }

    async function recover() {

      startRecovery()
      setRestoringWorkspace(true)

      try {

        const workspace = await restoreGeneration({
          scenarioGenerationId:
            savedWorkspace.scenarioGenerationId,

          testDataGenerationId:
            savedWorkspace.testDataGenerationId,

          testCaseGenerationId:
            savedWorkspace.testCaseGenerationId,

          coverageId:
            savedWorkspace.coverageId,
        })

        if (!workspace) {
          throw new Error('Unable to retrieve saved reports.')
        }

        if (
          workspace.scanId !== savedWorkspace.scanId ||
          workspace.scenarios.website_url !==
            project.website_url
        ) {
          throw new Error('Saved workspace does not match the project.')
        }

        const savedReports = [
          workspace.scenarios,
          workspace.testData,
          workspace.testCases,
          workspace.coverage,
        ].filter(Boolean)

        if (savedReports.some(
          (report) =>
            report.project_id != null &&
            String(report.project_id) !== String(project.id)
        )) {
          throw new Error('Saved reports belong to another project.')
        }

        if (savedReports.some(
          (report) => report.project_id == null
        )) {

          const confirmed = window.confirm(
            'Recover saved legacy reports? Project ownership cannot be fully verified.'
          )

          if (!confirmed) {
            cancelRecovery()
            return
          }

        }

        const result = await restoreWorkspace(workspace)

        if (!result) {
          throw new Error('Workspace restoration failed.')
        }

        setConfiguration({
          ...INITIAL_CONFIGURATION,
          projectId: String(project.id),
          scanId: workspace.scanId,
          maxScenarios: Math.min(
            50,
            Math.max(1, workspace.scenarios.test_scenarios.length)
          ),
          allowAI: false,
        })

        setRequirements('')
        setRestoredWorkspace(true)
        setSelectedScenario(null)

        setActiveTab(
          workspace.coverage ? 'coverage' :
          workspace.testCases ? 'test-cases' :
          workspace.testData ? 'test-data' :
          'scenarios'
        )

        completeRecovery()

        toast.success(
          'Previous generation workspace recovered.'
        )

      } catch (err) {

        failRecovery(
          err instanceof Error
            ? err.message
            : 'Automatic recovery failed.'
        )

      } finally {

        setRestoringWorkspace(false)

      }

    }

    recover()

  }, [
    recoveryStatus,
    savedWorkspace,
    projectsLoading,
    historyLoading,
    generationHistoryLoading,
    busy,
    projectsError,
    historyError,
    generationHistoryError,
    projects,
    reports,
    restoreGeneration,
    restoreWorkspace,
    startRecovery,
    completeRecovery,
    failRecovery,
    cancelRecovery,
  ])

  // Automatically save generated workspace references

  useEffect(() => {

    if (
      busy ||
      projectsLoading ||
      historyLoading ||
      !selectedProject ||
      !scanReady ||
      !scenarioResult?.generation_id
    ) {
      return
    }

    const workspace = {

      projectId:
        String(selectedProject.id),

      scanId:
        configuration.scanId,

      scenarioGenerationId:
        scenarioResult.generation_id,

      testDataGenerationId:
        testDataResult?.generation_id || null,

      testCaseGenerationId:
        testCaseResult?.generation_id || null,

      coverageId:
        coverageResult?.coverage_id || null,

    }

    const saved = saveWorkspace(workspace)

    if (!saved) {

      console.warn(
        'Workspace references could not be saved.'
      )

    }

  }, [
    busy,
    projectsLoading,
    historyLoading,
    selectedProject,
    scanReady,
    configuration.scanId,
    scenarioResult,
    testDataResult,
    testCaseResult,
    coverageResult,
  ])





  // Additional locators

  const extraLocators = [
    ...new Set(
      configuration.extraLocators
        .split('\n')
        .map((locator) => locator.trim())
        .filter(Boolean)
    ),
  ]


  // Generation permissions

  const canGenerateScenarios = Boolean(
    scanReady &&
    configuration.allowAI &&
    !busy &&
    !projectsLoading &&
    !historyLoading
  )

  const canGenerateTestData = Boolean(
    scanReady &&
    scenarioResult &&
    !busy
  )

  
  console.table({
    scanReady: Boolean(scanReady),
    scenarioAvailable: Boolean(scenarioResult),
    testDataAvailable: Boolean(testDataResult),
    aiPermission: configuration.allowAI,
    locatorCount: extraLocators.length,
    locatorLimitValid: extraLocators.length <= 20,
    restoredWorkspace: restoredWorkspace,
    requirementsAvailable: Boolean(requirements.trim()),
    requirementsCondition: Boolean(
      !restoredWorkspace || requirements.trim()
    ),
    busy: busy,
    generationBusy: generationBusy,
    generationRestoring: generationRestoring,
    restoringWorkspace: restoringWorkspace,
})

  const canGenerateTestCases = Boolean(
    scanReady &&
    scenarioResult &&
    testDataResult &&
    configuration.allowAI &&
    extraLocators.length <= 20 &&
    (!restoredWorkspace || requirements.trim()) &&
    !busy
  )


  const canAnalyzeCoverage = Boolean(
    scanReady &&
    scenarioResult &&
    testCaseResult &&
    !busy
  )


  // Restore saved generation workspace

  async function handleRestoreGeneration(selection) {

    if (
      busy ||
      projectsLoading ||
      historyLoading
    ) return

    if (!selectedProject) {

      toast.error(
        'Select an active project before restoring.'
      )

      return

    }

    setRestoringWorkspace(true)

    try {

      const workspace =
        await restoreGeneration(selection)

      if (!workspace) return


      // Validate matching website scan

      const matchingScan = reports.find(
        (report) =>
          report.scan_id === workspace.scanId &&
          report.website_url ===
            selectedProject.website_url
      )

      if (!matchingScan) {

        toast.error(
          'Saved generation does not match the selected project website.'
        )

        return

      }


      // Validate website relationship

      if (
        workspace.scenarios.website_url !==
        selectedProject.website_url
      ) {

        toast.error(
          'Saved scenario website does not match the selected project.'
        )

        return

      }


      // Validate project relationships

      const savedReports = [
        workspace.scenarios,
        workspace.testData,
        workspace.testCases,
        workspace.coverage,
      ].filter(Boolean)

      const projectMismatch = savedReports.some(
        (report) =>
          report.project_id != null &&
          String(report.project_id) !==
            String(selectedProject.id)
      )

      if (projectMismatch) {

        toast.error(
          'A saved report belongs to a different project.'
        )

        return

      }


      // Confirm legacy report restoration

      const legacyReports = savedReports.some(
        (report) => report.project_id == null
      )

      if (legacyReports) {

        const confirmed = window.confirm(
          'Some saved reports do not contain a project ID. ' +
          'Their available scan and generation relationships match. ' +
          'Project ownership cannot be fully verified. ' +
          'Restore these reports into the selected local workspace?'
        )

        if (!confirmed) return

      }


      // Restore validated workspace

      const result =
        await restoreWorkspace(workspace)

      if (!result) return


      // Restore configuration

      setConfiguration({
        ...INITIAL_CONFIGURATION,

        projectId:
          String(selectedProject.id),

        scanId:
          workspace.scanId,

        maxScenarios:
          Math.min(
            50,
            Math.max(
              1,
              workspace.scenarios.test_scenarios.length
            )
          ),

        allowAI: false,
      })


      // Restore workspace states

      setRequirements('')
      setRestoredWorkspace(true)
      setSelectedScenario(null)


      // Open latest available result tab

      if (workspace.coverage) {

        setActiveTab('coverage')

      } else if (workspace.testCases) {

        setActiveTab('test-cases')

      } else if (workspace.testData) {

        setActiveTab('test-data')

      } else {

        setActiveTab('scenarios')

      }

      toast.success(
        'Saved generation workspace restored successfully.'
      )

    } catch (err) {

      toast.error(
        err instanceof Error
          ? err.message
          : 'Unable to restore the saved workspace.'
      )

    } finally {

      setRestoringWorkspace(false)

    }

  }


  // Configuration changes

  function handleConfigurationChange(next) {
    if (busy) return

    const selectionChanged =
      String(next.projectId) !== String(configuration.projectId) ||
      next.scanId !== configuration.scanId

    if (selectionChanged) {
      if (!resetGeneration()) return
      clearWorkspace()
      setRestoredWorkspace(false)
      setRequirements('')
      setSelectedScenario(null)
      setActiveTab('scenarios')
    }

    setConfiguration(next)
  }

  // Requirements changes

  function handleRequirementsChange(value) {
    if (busy || value === requirements) return
    setRequirements(value)
  }


  // Refresh project and history lists

  function handleRefresh() {

    if (busy) return

    refreshProjects()
    refreshHistory()
    refreshGenerationHistory()

  }


  // Reset complete workspace

  
  function handleReset() {

    if (busy) return

    const confirmed = window.confirm(
      'Reset the current workspace? Saved backend reports will remain available in Generation History.'
    )

    if (!confirmed) return

    if (!resetGeneration()) return

    const cleared = clearWorkspace()

    setRestoredWorkspace(false)
    setConfiguration(INITIAL_CONFIGURATION)
    setRequirements('')
    setSelectedScenario(null)
    setActiveTab('scenarios')

    if (!cleared) {

      toast.error(
        'Workspace reset, but browser references could not be cleared.'
      )

      return

    }

    toast.success(
      'Generation workspace reset. Saved reports are preserved.'
    )

  }



  // Stage 1: Website scan preprocessing

  async function handlePreprocess(scanId) {

    if (
      busy ||
      !selectedProject ||
      !selectedScan ||
      scanId !== configuration.scanId
    ) return

    if (
      scenarioResult &&
      !window.confirm(
        'Preprocess this scan again? Displayed generation results will be cleared. Saved reports will remain in history.'
      )
    ) return

    setRestoredWorkspace(false)
    setSelectedScenario(null)
    setActiveTab('scenarios')

    const result =
      await preprocessScan(scanId)

    if (result) {

      toast.success(
        `Scan preprocessed: ${result.total_usable_elements} usable elements.`
      )

    }

  }


  // Stage 2: Generate AI scenarios

  async function handleGenerateScenarios() {

    if (!canGenerateScenarios) return

    if (
      scenarioResult &&
      !window.confirm(
        'Generate a new scenario report? Existing displayed scenarios, test cases and coverage will be replaced. Saved reports will remain available in history.'
      )
    ) return

    setRestoredWorkspace(false)
    setSelectedScenario(null)

    const result =
      await generateScenarios({

        project_id:
          Number(configuration.projectId),

        scan_id:
          configuration.scanId,

        requirements:
          requirements.trim(),

        max_scenarios:
          Number(configuration.maxScenarios),

        allow_ai:
          configuration.allowAI,

      })

    if (result) {

      setActiveTab('scenarios')
      refreshGenerationHistory()

      toast.success(
        `${result.test_scenarios.length} scenarios generated.`
      )

    }

  }


  // Stage 3: Generate intelligent test data

  async function handleGenerateTestData() {

    if (!canGenerateTestData) return

    const result =
      await generateTestData(
        configuration.scanId
      )

    if (result) {

      setActiveTab('test-data')
      refreshGenerationHistory()

      toast.success(
        `${result.summary.total_test_data} test data candidates generated.`
      )

    }

  }


  // Stage 4: Generate AI test cases

  async function handleGenerateTestCases() {

    if (!canGenerateTestCases) return

    if (
      restoredWorkspace &&
      !window.confirm(
        'Confirm that the entered requirements and additional locators are correct for the recovered scenarios. Continue generating test cases?'
      )
    ) return

    const result =
      await generateTestCases({

        project_id:
          Number(configuration.projectId),

        scan_id:
          configuration.scanId,

        requirements:
          requirements.trim(),

        max_scenarios:
          Number(configuration.maxScenarios),

        max_cases:
          Number(configuration.maxCases),

        extra_locators:
          extraLocators,

        allow_ai:
          configuration.allowAI,

      })

    if (result) {

      setActiveTab('test-cases')
      refreshGenerationHistory()

      toast.success(
        `${result.test_cases.length} test cases generated.`
      )

    }

  }


  // Stage 5: Analyze coverage

  async function handleAnalyzeCoverage() {

    if (!canAnalyzeCoverage) return

    const result =
      await analyzeCoverage()

    if (result) {

      setActiveTab('coverage')
      refreshGenerationHistory()

      toast.success(
        `Coverage analysis completed: ${result.summary.scenario_coverage_percentage}%`
      )

    }

  }


  // Generation action configuration

  const actions = [

    {
      label: 'Generate Scenarios',

      description:
        'Create AI-powered positive and negative scenarios.',

      icon: Sparkles,

      operation: 'GENERATING_SCENARIOS',

      enabled: canGenerateScenarios,

      onClick: handleGenerateScenarios,
    },

    {
      label: 'Generate Test Data',

      description:
        'Generate boundary and equivalence partition values.',

      icon: Database,

      operation: 'GENERATING_TEST_DATA',

      enabled: canGenerateTestData,

      onClick: handleGenerateTestData,
    },

    {
      label: 'Generate Test Cases',

      description:
        'Create manual and automation-ready test cases.',

      icon: ClipboardCheck,

      operation: 'GENERATING_TEST_CASES',

      enabled: canGenerateTestCases,

      onClick: handleGenerateTestCases,
    },

    {
      label: 'Analyze Coverage',

      description:
        'Identify covered and uncovered scenarios.',

      icon: ChartPie,

      operation: 'ANALYZING_COVERAGE',

      enabled: canAnalyzeCoverage,

      onClick: handleAnalyzeCoverage,
    },

  ]


  // Result tabs

  const tabs = [

    {
      id: 'scenarios',

      label: 'Scenarios',

      count: scenarios.length,

      available: Boolean(scenarioResult),
    },

    {
      id: 'test-data',

      label: 'Test Data',

      count:
        testDataResult?.summary?.total_test_data ?? 0,

      available: Boolean(testDataResult),
    },

    {
      id: 'test-cases',

      label: 'Test Cases',

      count: testCases.length,

      available: Boolean(testCaseResult),
    },

    {
      id: 'coverage',

      label: 'Coverage',

      count: null,

      available: Boolean(coverageResult),
    },

  ]

  const activeTabAvailable = tabs.some(
    (tab) =>
      tab.id === activeTab && tab.available
  )


  return (

    <div className="space-y-6">

      {/* Page header */}

      <header className="flex flex-wrap items-center justify-between gap-4">

        <div className="flex items-center gap-4">

          <div className="rounded-2xl bg-brand/15 p-4 text-brand-light">

            <Sparkles size={30} />

          </div>

          <div>

            <h1 className="text-2xl font-bold">

              AI Test Generation

            </h1>

            <p className="mt-1 text-sm text-text-secondary">

              Generate intelligent test scenarios,
              test data and test cases.

            </p>

          </div>

        </div>

        <div className="flex flex-wrap gap-2">

          <button
            type="button"
            onClick={handleRefresh}
            disabled={busy}
            className="flex items-center gap-2 rounded-lg border border-border bg-panel px-4 py-2.5 text-sm hover:bg-panel-hover disabled:opacity-50"
          >

            <RefreshCw size={17} />

            Refresh

          </button>

          <button
            type="button"
            onClick={handleReset}
            disabled={busy}
            className="rounded-lg border border-border bg-panel px-4 py-2.5 text-sm hover:bg-panel-hover disabled:opacity-50"
          >

            Reset Workspace

          </button>

        </div>

      </header>


      {/* Human review warning */}

      <div className="flex items-start gap-3 rounded-xl border border-warning/20 bg-warning/5 p-4">

        <ShieldCheck
          size={23}
          className="shrink-0 text-warning"
        />

        <div>

          <p className="text-sm font-semibold text-warning">

            Human Review Required

          </p>

          <p className="mt-1 text-xs leading-relaxed text-text-secondary">

            AI-generated test cases are proposals.
            Review and approve them before execution.
            Use only authorized testing environments
            and synthetic test data.

          </p>

        </div>

      </div>


      {/* API errors */}

      {(projectsError || historyError || error) && (

        <div
          role="alert"
          className="space-y-2 rounded-xl border border-danger/30 bg-danger/10 p-4"
        >

          <div className="flex items-center gap-2 text-danger">

            <AlertCircle size={20} />

            <p className="flex-1 text-sm font-semibold">

              Operation Error

            </p>

            {error && (

              <button
                type="button"
                onClick={clearError}
                aria-label="Dismiss generation error"
              >

                <X size={18} />

              </button>

            )}

          </div>

          {projectsError && (

            <p className="text-sm">

              Projects: {projectsError}

            </p>

          )}

          {historyError && (

            <p className="text-sm">

              Scan history: {historyError}

            </p>

          )}

          {error && (

            <p className="text-sm">

              {error}

            </p>

          )}

        </div>

      )}


      {/* Configuration and generation progress */}

      <div className="grid items-start gap-6 xl:grid-cols-2">

        <GenerationConfiguration

          projects={projects}

          reports={reports}

          projectsLoading={projectsLoading}

          reportsLoading={historyLoading}

          configuration={configuration}

          onChange={handleConfigurationChange}

          onPreprocess={handlePreprocess}

          busy={busy}

          activeOperation={activeOperation}

        />

        <GenerationProgress

          activeOperation={activeOperation}

          processedScan={processedScan}

          scenarioResult={scenarioResult}

          testDataResult={testDataResult}

          testCaseResult={testCaseResult}

          coverageResult={coverageResult}

        />

      </div>

          {recoveryError && (

        <div
          role="alert"
          className="rounded-xl border border-danger/30 bg-danger/10 p-4"
        >

          <p className="font-semibold text-danger">
            Automatic Recovery Failed
          </p>

          <p className="mt-2 text-sm text-text-secondary">
            {recoveryError}
          </p>

          <p className="mt-2 text-xs text-text-secondary">
            You can restore your saved reports manually
            using Generation History.
          </p>

        </div>

      )}
      {/* Saved generation history */}

      <GenerationHistory

        history={generationHistory}

        loading={generationHistoryLoading}

        restoring={
          generationRestoring ||
          restoringWorkspace ||
          activeOperation === 'RESTORING_WORKSPACE'
        }

        historyError={generationHistoryError}

        restoreError={restoreError}

        onRefresh={refreshGenerationHistory}

        onRestore={handleRestoreGeneration}

        disabled={
          busy ||
          projectsLoading ||
          historyLoading
        }

      />


      {/* Recovered workspace information */}

      {restoredWorkspace && (

        <div className="rounded-xl border border-warning/30 bg-warning/10 p-4">

          <div className="flex items-center gap-2">

            <RefreshCw
              size={20}
              className="text-warning"
            />

            <p className="text-sm font-semibold text-warning">

              Recovered Workspace

            </p>

          </div>

          <p className="mt-2 text-xs leading-relaxed text-text-secondary">

            Previously generated reports have been restored.

            Original requirements and generation settings
            may not be available.

            Reenter and verify them before generating
            additional test cases.

            Changing these settings will not regenerate
            recovered scenarios automatically.

            Generate new scenarios if requirements
            have materially changed.

            Legacy report project ownership may remain
            unverified.

          </p>

          <div className="mt-4 grid grid-cols-2 gap-3 md:grid-cols-4">

            {[
              [
                'Scenarios',
                scenarios.length,
              ],
              [
                'Test Data',
                testDataResult?.summary?.total_test_data ?? 0,
              ],
              [
                'Test Cases',
                testCases.length,
              ],
              [
                'Coverage',
                coverageResult
                  ? `${coverageResult.summary.scenario_coverage_percentage}%`
                  : 'Pending',
              ],
            ].map(([label, value]) => (

              <div
                key={label}
                className="rounded-lg border border-border bg-sidebar p-3"
              >

                <p className="text-xs text-text-secondary">

                  {label}

                </p>

                <p className="mt-1 text-xl font-bold text-brand-light">

                  {value}

                </p>

              </div>

            ))}

          </div>

        </div>

      )}


      {/* Requirements editor */}

      <RequirementsEditor

        requirements={requirements}

        onChange={handleRequirementsChange}

        disabled={busy}

        websiteUrl={selectedProject?.website_url || ''}

      />


      {/* Processed scan information */}

      {processedScan && (

        <section className="rounded-2xl border border-border bg-panel p-5">

          <div className="flex items-center gap-3">

            <CheckCircle2
              size={24}
              className="text-success"
            />

            <div>

              <h2 className="font-semibold">

                Processed Website Scan

              </h2>

              <p className="mt-1 text-xs text-text-secondary">

                {processedScan.application_name}

              </p>

            </div>

          </div>

          <div className="mt-5 grid grid-cols-2 gap-3 md:grid-cols-4">

            {[
              [
                'Detected Elements',
                processedScan.total_detected_elements,
              ],
              [
                'Usable Elements',
                processedScan.total_usable_elements,
              ],
              [
                'Forms',
                processedScan.forms?.length ?? 0,
              ],
              [
                'Status',
                scanReady ? 'Ready' : 'Selection changed',
              ],
            ].map(([label, value]) => (

              <div
                key={label}
                className="rounded-xl border border-border bg-sidebar p-4"
              >

                <p className="text-xs text-text-secondary">

                  {label}

                </p>

                <p className="mt-2 text-xl font-bold text-brand-light">

                  {value ?? '—'}

                </p>

              </div>

            ))}

          </div>

          <p className="mt-4 break-all font-mono text-xs text-text-secondary">

            Scan ID: {processedScan.source_scan_id}

          </p>

        </section>

      )}


      {/* Generation actions */}

      <section className="rounded-2xl border border-border bg-panel p-6">

        <h2 className="text-lg font-semibold">

          Generation Actions

        </h2>

        <p className="mt-1 text-xs text-text-secondary">

          Complete each stage in sequence.

        </p>

        <div className="mt-5 grid gap-4 md:grid-cols-2">

          {actions.map((action) => {

            const Icon = action.icon

            const isActive =
              activeOperation === action.operation

            return (

              <button
                key={action.operation}
                type="button"
                disabled={!action.enabled}
                onClick={action.onClick}
                className="flex items-start gap-4 rounded-xl border border-brand/30 bg-brand/10 p-5 text-left transition hover:bg-brand/20 disabled:cursor-not-allowed disabled:opacity-40"
              >

                <div className="rounded-lg bg-brand/20 p-3 text-brand-light">

                  {isActive ? (

                    <LoaderCircle
                      size={23}
                      className="animate-spin"
                    />

                  ) : (

                    <Icon size={23} />

                  )}

                </div>

                <div>

                  <p className="text-sm font-semibold">

                    {isActive
                      ? 'Processing...'
                      : action.label}

                  </p>

                  <p className="mt-2 text-xs leading-relaxed text-text-secondary">

                    {action.description}

                  </p>

                </div>

              </button>

            )

          })}

        </div>

        {!scanReady && (

          <p className="mt-4 text-xs text-warning">

            Select a project and preprocess a website
            scan to begin, or restore a saved generation.

          </p>

        )}

        {scanReady && !configuration.allowAI && (

          <p className="mt-4 text-xs text-warning">

            Enable AI processing permission before
            generating scenarios or test cases.

          </p>

        )}

        {restoredWorkspace && !requirements.trim() && (

          <p className="mt-4 text-xs text-warning">

            Reenter and verify the original requirements
            before generating additional test cases.

          </p>

        )}

        {extraLocators.length > 20 && (

          <p className="mt-4 text-xs text-danger">

            A maximum of 20 additional locators
            is allowed.

          </p>

        )}

      </section>


      {/* Database persistence status */}

      {(scenarioResult || testCaseResult) && (

        <section className="rounded-xl border border-border bg-panel p-4">

          <div className="flex items-center gap-2">

            <Database
              size={19}
              className="text-brand-light"
            />

            <h2 className="text-sm font-semibold">

              Database Persistence

            </h2>

          </div>

          <div className="mt-3 space-y-2 text-xs text-text-secondary">

            {scenarioResult && (

              <p>

                Scenario report:{' '}

                {scenarioResult.database?.status ||
                  'Not reported'}

              </p>

            )}

            {testCaseResult && (

              <p>

                Test case report:{' '}

                {testCaseResult.database?.status ||
                  'Not reported'}

              </p>

            )}

            {restoredWorkspace && (

              <p className="text-warning">

                Saved JSON reports have been recovered.
                Database persistence must be verified separately.

              </p>

            )}

          </div>

        </section>

      )}


      {/* Generation results */}

      <section className="space-y-5">

        <div>

          <h2 className="text-xl font-semibold">

            Generation Results

          </h2>

          <p className="mt-1 text-xs text-text-secondary">

            Inspect and analyze generated testing artifacts.

          </p>

        </div>

        <div className="flex flex-wrap gap-2 rounded-xl border border-border bg-panel p-2">

          {tabs.map((tab) => (

            <button
              key={tab.id}
              type="button"
              disabled={!tab.available}
              onClick={() => setActiveTab(tab.id)}
              aria-pressed={activeTab === tab.id}
              className={`rounded-lg px-4 py-3 text-sm transition disabled:cursor-not-allowed disabled:opacity-40 ${
                activeTab === tab.id && tab.available
                  ? 'bg-brand text-white'
                  : 'text-text-secondary hover:bg-panel-hover'
              }`}
            >

              {tab.label}

              {tab.available && tab.count !== null && (

                <span className="ml-2 rounded-md bg-black/20 px-2 py-1 text-xs">

                  {tab.count}

                </span>

              )}

            </button>

          ))}

        </div>


        {/* Empty result state */}

        {!activeTabAvailable && (

          <div className="flex min-h-64 flex-col items-center justify-center rounded-2xl border border-dashed border-border bg-panel p-8 text-center">

            <ScanLine
              size={44}
              className="text-brand-light"
            />

            <h3 className="mt-4 font-semibold">

              No Results for This Stage

            </h3>

            <p className="mt-2 max-w-md text-sm text-text-secondary">

              Complete the required generation stage
              or restore saved reports from Generation History.

            </p>

          </div>

        )}


        {/* Scenario results */}

        {activeTab === 'scenarios' && scenarioResult && (

          <ScenarioTable

            key={scenarioResult.generation_id}

            scenarios={scenarios}

            onInspect={setSelectedScenario}

          />

        )}


        {/* Test data results */}

        {activeTab === 'test-data' && testDataResult && (

          <TestDataPreview

            key={testDataResult.generation_id}

            result={testDataResult}

            elements={elements}

          />

        )}


        {/* Test case results */}

        {activeTab === 'test-cases' && testCaseResult && (

          <TestCasePreview

            key={testCaseResult.generation_id}

            result={testCaseResult}

          />

        )}


        {/* Coverage results */}

        {activeTab === 'coverage' && coverageResult && (

          <CoverageSummary

            result={coverageResult}

          />

        )}

      </section>


      {/* Scenario details dialog */}

      {selectedScenario && (

        <ScenarioDetails

          scenario={selectedScenario}

          elements={elements}

          onClose={() => setSelectedScenario(null)}

        />

      )}

    </div>

  )

}

export default AIGeneration
