
const STORAGE_KEY = 'bugpilot_ai_generation_workspace_v1'

const PATTERNS = {
  scan: /^SCAN_[A-F0-9]{32}$/,
  scenario: /^GEN_[A-F0-9]{32}$/,
  testData: /^TDGEN_[A-F0-9]{32}$/,
  testCase: /^TCGEN_[A-F0-9]{32}$/,
  coverage: /^COV_[A-F0-9]{32}$/,
}


// Validate saved workspace references

function validateWorkspace(workspace) {

  if (
    !workspace ||
    typeof workspace !== 'object' ||
    workspace.version !== 1
  ) {
    return false
  }

  if (
    !Number.isSafeInteger(Number(workspace.projectId)) ||
    Number(workspace.projectId) <= 0
  ) {
    return false
  }

  if (!PATTERNS.scan.test(workspace.scanId || '')) {
    return false
  }

  if (
    !PATTERNS.scenario.test(
      workspace.scenarioGenerationId || ''
    )
  ) {
    return false
  }

  if (
    workspace.testDataGenerationId &&
    !PATTERNS.testData.test(
      workspace.testDataGenerationId
    )
  ) {
    return false
  }

  if (
    workspace.testCaseGenerationId &&
    !PATTERNS.testCase.test(
      workspace.testCaseGenerationId
    )
  ) {
    return false
  }

  if (
    workspace.coverageId &&
    (
      !workspace.testCaseGenerationId ||
      !PATTERNS.coverage.test(workspace.coverageId)
    )
  ) {
    return false
  }

  return true
}


// Save workspace references

export function saveWorkspace(workspace) {

  try {

    const data = {

      version: 1,

      projectId:
        String(workspace.projectId),

      scanId:
        workspace.scanId,

      scenarioGenerationId:
        workspace.scenarioGenerationId,

      testDataGenerationId:
        workspace.testDataGenerationId || null,

      testCaseGenerationId:
        workspace.testCaseGenerationId || null,

      coverageId:
        workspace.coverageId || null,

      savedAt:
        new Date().toISOString(),

    }

    if (!validateWorkspace(data)) {
      return false
    }

    localStorage.setItem(
      STORAGE_KEY,
      JSON.stringify(data)
    )

    return true

  } catch (error) {

    console.warn(
      'Unable to save generation workspace.',
      error
    )

    return false

  }

}


// Load saved workspace references

export function loadWorkspace() {

  try {

    const saved = localStorage.getItem(
      STORAGE_KEY
    )

    if (!saved) {
      return null
    }

    const workspace = JSON.parse(saved)

    if (!validateWorkspace(workspace)) {
      return null
    }

    return workspace

  } catch (error) {

    console.warn(
      'Unable to load generation workspace.',
      error
    )

    return null

  }

}


// Clear workspace references

export function clearWorkspace() {

  try {

    localStorage.removeItem(STORAGE_KEY)

    return true

  } catch (error) {

    console.warn(
      'Unable to clear generation workspace.',
      error
    )

    return false

  }

}
