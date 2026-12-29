
import { useState, useEffect } from 'react'

import { loadWorkspace } from '../utils/workspaceStorage'


export function useWorkspaceRecovery() {

  const [savedWorkspace, setSavedWorkspace] =
    useState(() => loadWorkspace())

  const [recoveryStatus, setRecoveryStatus] =
    useState(() =>
      loadWorkspace() ? 'PENDING' : 'NOT_AVAILABLE'
    )

  const [recoveryError, setRecoveryError] =
    useState(null)


  // Reload saved workspace references

  function reloadSavedWorkspace() {

    const workspace = loadWorkspace()

    setSavedWorkspace(workspace)
    setRecoveryError(null)

    setRecoveryStatus(
      workspace ? 'PENDING' : 'NOT_AVAILABLE'
    )

  }


  // Begin workspace recovery

  function startRecovery() {

    setRecoveryStatus('RESTORING')
    setRecoveryError(null)

  }


  // Mark successful recovery

  function completeRecovery() {

    setRecoveryStatus('COMPLETED')
    setRecoveryError(null)

  }


  // Handle unsuccessful recovery

  function failRecovery(message) {

    setRecoveryStatus('FAILED')

    setRecoveryError(
      message || 'Unable to recover saved workspace.'
    )

  }


  // Cancel workspace recovery

  function cancelRecovery() {

    setRecoveryStatus('CANCELLED')
    setRecoveryError(null)

  }


  // Detect browser storage changes

  useEffect(() => {

    function handleStorageChange(event) {

      if (
        event.key ===
          'bugpilot_ai_generation_workspace_v1' ||
        event.key === null
      ) {

        setSavedWorkspace(loadWorkspace())

      }

    }

    window.addEventListener(
      'storage',
      handleStorageChange
    )

    return () => {

      window.removeEventListener(
        'storage',
        handleStorageChange
      )

    }

  }, [])


  return {

    savedWorkspace,
    recoveryStatus,
    recoveryError,

    recovering:
      recoveryStatus === 'RESTORING',

    recoveryPending:
      recoveryStatus === 'PENDING',

    recoveryCompleted:
      recoveryStatus === 'COMPLETED',

    reloadSavedWorkspace,
    startRecovery,
    completeRecovery,
    failRecovery,
    cancelRecovery,

  }

}
