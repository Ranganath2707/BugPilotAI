
import {
  useState,
  useEffect,
  useCallback,
  useRef,
} from 'react'

import { scannerService } from '../services/scannerService'
import { getApiError } from '../services/api'

export function useScanner() {
  const [reports, setReports] = useState([])
  const [selectedReport, setSelectedReport] = useState(null)
  const [scanResult, setScanResult] = useState(null)

  const [historyLoading, setHistoryLoading] = useState(true)
  const [reportLoading, setReportLoading] = useState(false)
  const [scanning, setScanning] = useState(false)

  const [historyError, setHistoryError] = useState(null)
  const [reportError, setReportError] = useState(null)
  const [scanError, setScanError] = useState(null)

  const [refreshKey, setRefreshKey] = useState(0)

  const scanLock = useRef(false)
  const reportController = useRef(null)

  useEffect(() => {
    const controller = new AbortController()

    scannerService
      .getReports(controller.signal)
      .then((result) => {
        if (controller.signal.aborted) return

        setReports(result)
        setHistoryError(null)
      })
      .catch((error) => {
        if (controller.signal.aborted) return

        setHistoryError(getApiError(error))
      })
      .finally(() => {
        if (controller.signal.aborted) return

        setHistoryLoading(false)
      })

    return () => controller.abort()
  }, [refreshKey])

  useEffect(() => {
    return () => {
      reportController.current?.abort()
    }
  }, [])

  const refreshHistory = useCallback(() => {
    setHistoryLoading(true)
    setHistoryError(null)

    setRefreshKey((previous) => previous + 1)
  }, [])

  const loadReport = useCallback(async (scanId) => {
    reportController.current?.abort()

    const controller = new AbortController()

    reportController.current = controller

    setReportLoading(true)
    setReportError(null)
    setSelectedReport(null)

    try {
      const report = await scannerService.getReport(
        scanId,
        controller.signal
      )

      if (controller.signal.aborted) return null

      setSelectedReport(report)

      return report
    } catch (error) {
      if (controller.signal.aborted) return null

      setReportError(getApiError(error))

      return null
    } finally {
      if (!controller.signal.aborted) {
        setReportLoading(false)
      }
    }
  }, [])

  const startScan = useCallback(
    async (payload) => {
      if (scanLock.current) return null

      scanLock.current = true

      setScanning(true)
      setScanError(null)
      setScanResult(null)
      setSelectedReport(null)
      setReportError(null)

      reportController.current?.abort()
      setReportLoading(false)

      try {
        const result =
          await scannerService.scanWebsite(payload)

        setScanResult(result)

        refreshHistory()

        await loadReport(result.scan_id)

        return result
      } catch (error) {
        setScanError(getApiError(error))

        throw error
      } finally {
        scanLock.current = false
        setScanning(false)
      }
    },
    [refreshHistory, loadReport]
  )

  return {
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
  }
}
