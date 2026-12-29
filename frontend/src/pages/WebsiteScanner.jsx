
import { useState } from 'react'

import {
  ScanLine,
  Globe,
  AlertCircle,
  LoaderCircle,
  CheckCircle2,
  Database,
  Sparkles,
  RefreshCw,
} from 'lucide-react'

import { toast } from 'sonner'

import { useProjects } from '../hooks/useProjects'
import { useScanner } from '../hooks/useScanner'

import ScanConfiguration from '../components/scanner/ScanConfiguration'
import ScanSummary from '../components/scanner/ScanSummary'
import ElementDistribution from '../components/scanner/ElementDistribution'
import ElementTable from '../components/scanner/ElementTable'
import ElementDetails from '../components/scanner/ElementDetails'
import ScanHistory from '../components/scanner/ScanHistory'
import FormDetails from '../components/scanner/FormDetails'

function WebsiteScanner() {
  const [selectedElement, setSelectedElement] =
    useState(null)

  const {
    projects,
    loading: projectsLoading,
    error: projectsError,
    refresh: refreshProjects,
  } = useProjects()

  const {
    reports,
    selectedReport,
    scanResult,

    historyLoading,
    reportLoading,
    scanning,

    historyError,
    reportError,
    scanError,

    refreshHistory,
    loadReport,
    startScan,
  } = useScanner()

  const websiteData =
    selectedReport?.website_data

  const summary =
    selectedReport?.scan_summary

  const currentScanResult =
    scanResult?.scan_id === selectedReport?.scan_id
      ? scanResult
      : null

  async function handleScan(payload) {
    setSelectedElement(null)

    try {
      const result = await startScan(payload)

      if (result) {
        toast.success(
          'Website scan completed successfully.'
        )
      }
    } catch {
      toast.error('Website scanning failed.')
    }
  }

  async function handleSelectReport(scanId) {
    setSelectedElement(null)

    await loadReport(scanId)
  }

  return (
    <div className="space-y-6">

      {/* Page heading */}

      <div className="flex flex-wrap items-center justify-between gap-4">

        <div className="flex items-center gap-4">

          <div className="rounded-2xl bg-brand/15 p-4 text-brand-light">
            <ScanLine size={32} />
          </div>

          <div>

            <h1 className="text-2xl font-bold sm:text-3xl">
              Intelligent Website Scanner
            </h1>

            <p className="mt-2 text-sm text-text-secondary">
              Discover website elements, automation
              locators and validation rules.
            </p>

          </div>

        </div>

        <button
          disabled={scanning || projectsLoading}
          onClick={refreshProjects}
          className="flex items-center gap-2 rounded-xl border border-border bg-panel px-4 py-3 text-sm text-text-secondary hover:text-brand-light"
        >

          <RefreshCw
            size={17}
            className={
              projectsLoading ? 'animate-spin' : ''
            }
          />

          Refresh Projects

        </button>

      </div>

      {/* Project loading error */}

      {projectsError && (
        <div
          role="alert"
          className="flex items-start gap-3 rounded-xl border border-danger/30 bg-danger/10 p-4 text-sm text-danger"
        >

          <AlertCircle
            size={20}
            className="shrink-0"
          />

          <div>
            <p className="font-semibold">
              Unable to retrieve projects
            </p>

            <p className="mt-1">
              {projectsError}
            </p>
          </div>

        </div>
      )}

      {/* Configuration and history */}

      <div className="grid grid-cols-1 items-start gap-6 xl:grid-cols-2">

        <ScanConfiguration
          projects={projects}
          projectsLoading={
            projectsLoading || Boolean(projectsError)
          }
          scanning={scanning}
          onScan={handleScan}
        />

        <ScanHistory
          reports={reports}
          loading={historyLoading}
          error={historyError}
          scanning={scanning}
          reportLoading={reportLoading}
          selectedScanId={selectedReport?.scan_id}
          onSelect={handleSelectReport}
          onRefresh={refreshHistory}
        />

      </div>

      {/* Scan errors */}

      {scanError && (
        <div
          role="alert"
          className="flex items-start gap-3 rounded-xl border border-danger/30 bg-danger/10 p-5 text-danger"
        >

          <AlertCircle
            size={22}
            className="shrink-0"
          />

          <div>

            <h3 className="font-semibold">
              Website Scan Failed
            </h3>

            <p className="mt-2 text-sm">
              {scanError}
            </p>

            <p className="mt-2 text-xs">
              Verify that the target website and
              backend server are running.
            </p>

          </div>

        </div>
      )}

      {/* Scan request in progress */}

      {scanning && (
        <div
          role="status"
          className="rounded-2xl border border-brand/30 bg-brand/5 p-10 text-center"
        >

          <LoaderCircle
            size={42}
            className="mx-auto animate-spin text-brand-light"
          />

          <h3 className="mt-4 text-lg font-semibold">
            Scanning Website
          </h3>

          <p className="mt-2 text-sm text-text-secondary">
            Playwright is inspecting the authorized
            website and preparing the scan report.
          </p>

        </div>
      )}

      {/* Report loading */}

      {reportLoading && !scanning && (
        <div
          role="status"
          className="rounded-2xl border border-border bg-panel p-10 text-center"
        >

          <LoaderCircle
            size={32}
            className="mx-auto animate-spin text-brand-light"
          />

          <p className="mt-3 text-sm text-text-secondary">
            Loading scan report...
          </p>

        </div>
      )}

      {/* Report errors */}

      {reportError && (
        <div
          role="alert"
          className="rounded-xl border border-danger/30 bg-danger/10 p-5 text-sm text-danger"
        >

          <p className="font-semibold">
            Unable to load scan report
          </p>

          <p className="mt-2">
            {reportError}
          </p>

        </div>
      )}

      {/* Initial empty state */}

      {!selectedReport &&
        !scanning &&
        !reportLoading &&
        !scanError &&
        !reportError && (

          <div className="rounded-2xl border border-dashed border-border bg-panel p-12 text-center">

            <div className="mx-auto flex size-20 items-center justify-center rounded-2xl bg-brand/10 text-brand-light">
              <Globe size={40} />
            </div>

            <h2 className="mt-5 text-xl font-semibold">
              No Scan Report Selected
            </h2>

            <p className="mx-auto mt-3 max-w-lg text-sm leading-relaxed text-text-secondary">
              Select an active project and start
              an authorized website scan, or open
              an existing report from scan history.
            </p>

          </div>

        )}

      {/* Selected scan report */}

      {selectedReport && websiteData && (

        <div className="space-y-6">

          {/* Report information */}

          <section className="rounded-2xl border border-border bg-panel p-6">

            <div className="flex flex-wrap items-start justify-between gap-4">

              <div className="flex min-w-0 items-start gap-3">

                <div className="rounded-xl bg-success/10 p-3 text-success">
                  <CheckCircle2 size={25} />
                </div>

                <div className="min-w-0">

                  <h2 className="text-xl font-semibold">
                    {websiteData.page_title}
                  </h2>

                  <p className="mt-2 break-all text-sm text-brand-light">
                    {websiteData.current_url}
                  </p>

                  <p className="mt-2 text-xs text-text-secondary">
                    Scan report retrieved successfully
                  </p>

                </div>

              </div>

              <span className="rounded-lg bg-sidebar px-3 py-2 text-xs text-text-secondary">
                HTTP Status: {websiteData.http_status ?? 'Unknown'}
              </span>

            </div>

            <div className="mt-6 grid grid-cols-1 gap-4 md:grid-cols-2">

              <div className="rounded-xl bg-sidebar p-4">

                <p className="text-xs text-text-secondary">
                  Scan ID
                </p>

                <p className="mt-2 break-all text-xs text-brand-light">
                  {selectedReport.scan_id}
                </p>

              </div>

              <div className="rounded-xl bg-sidebar p-4">

                <p className="text-xs text-text-secondary">
                  Scan Date
                </p>

                <p className="mt-2 text-sm">
                  {new Date(
                    selectedReport.scan_date
                  ).toLocaleString('en-IN')}
                </p>

              </div>

            </div>

            {currentScanResult && (

              <div className="mt-4 flex items-center gap-3 rounded-xl border border-brand/20 bg-brand/5 p-4">

                <Database
                  size={22}
                  className="text-brand-light"
                />

                <div>

                  <p className="text-sm font-medium">
                    Database Storage
                  </p>

                  <p className="mt-1 text-xs text-text-secondary">
                    Project ID: {currentScanResult.project_id ?? 'Not specified'}
                    {' | '}
                    Status: {currentScanResult.database_status ?? 'Unknown'}
                  </p>

                </div>

              </div>

            )}

          </section>

          {/* Summary metrics */}

          <ScanSummary summary={summary} />

          {/* Distribution and forms */}

          <div className="grid grid-cols-1 items-start gap-6 xl:grid-cols-2">

            <ElementDistribution
              elementCounts={
                websiteData.element_counts
              }
            />

            <FormDetails
              forms={websiteData.forms || []}
            />

          </div>

          {/* Searchable element table */}

          <ElementTable
            key={selectedReport.scan_id}
            elements={websiteData.elements || []}
            onInspect={setSelectedElement}
          />

          {/* Future AI module integration */}

          <section className="rounded-2xl border border-brand/30 bg-brand/5 p-6">

            <div className="flex items-start gap-4">

              <div className="rounded-xl bg-brand/15 p-4 text-brand-light">
                <Sparkles size={28} />
              </div>

              <div>

                <h2 className="text-lg font-semibold">
                  AI Test Generation
                </h2>

                <p className="mt-2 text-sm leading-relaxed text-text-secondary">
                  This scan report contains the
                  element metadata and validation
                  rules needed for AI-assisted
                  test scenario generation.
                </p>

                <p className="mt-3 text-xs text-brand-light">
                  AI Generation integration will
                  be implemented in Step 78.
                </p>

              </div>

            </div>

          </section>

        </div>

      )}

      {/* Element inspector dialog */}

      {selectedElement && (
        <ElementDetails
          element={selectedElement}
          onClose={() => setSelectedElement(null)}
        />
      )}

    </div>
  )
}

export default WebsiteScanner
