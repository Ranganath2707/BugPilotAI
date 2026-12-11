
# BugPilot AI - Development Log

## Day 1: Project Setup and Automation Foundation

Date: 11 December 2026

### Objectives

- Set up the project development environment.
- Learn browser automation using Playwright.
- Implement functional login testing.
- Integrate the Pytest framework.

### Completed Tasks

- Created project folder structure.
- Configured Python virtual environment.
- Installed Playwright and Pytest.
- Installed pytest-playwright.
- Installed Chromium browser.
- Configured .gitignore.
- Generated requirements.txt.
- Implemented first browser automation script.
- Implemented successful login automation.
- Implemented four functional test cases.
- Configured failure screenshots and traces.
- Prepared project README documentation.

### Test Execution Results

Total Test Cases: 4
Passed: 4
Failed: 0
Pass Percentage: 100%
Execution Time: 9.63 seconds
Warnings: 1

### Concepts Learned

- Python virtual environments
- Browser automation
- CSS selectors
- Playwright locators
- Automated data entry
- Assertions
- Exception handling
- Screenshot generation
- Pytest fixtures
- Positive and negative testing
- Headless and headed execution

### Known Issues

A Pytest fixture deprecation warning was observed.
It did not affect test execution results.

### Next Tasks

- Create GitHub repository.
- Push initial project implementation.
- Develop reusable automation functions.
- Implement parameterized testing.
- Develop JSON-based dynamic execution engine.
- Generate structured test execution results.

---

# Day 2 - Dynamic Test Execution and Evidence Collection

Date: 11 December 2026

## Objectives

- Develop reusable browser automation components.
- Implement parameterized testing.
- Store test cases in JSON format.
- Develop a dynamic test execution engine.
- Generate structured execution reports.
- Automatically capture screenshot evidence.
- Verify failure detection.

## Tasks Completed

1. Implemented BrowserManager for browser lifecycle
   management.

2. Implemented BrowserActions for reusable browser
   operations.

3. Developed six parameterized login test cases.

4. Created JSON-based test case definitions.

5. Developed a dynamic test execution engine.

6. Implemented test case and action validation.

7. Implemented command-line test file selection.

8. Added headed and headless execution modes.

9. Implemented PASS, FAIL and ERROR identification.

10. Developed JSON and CSV execution report generation.

11. Implemented automatic screenshot evidence.

12. Added failed step and failed action identification.

13. Implemented timestamp-based evidence filenames.

14. Performed intentional assertion failure testing.

## Files Created or Updated

- core/__init__.py
- core/browser_manager.py
- core/actions.py
- core/engine.py
- core/reporter.py
- tests/test_parameterized_login.py
- test_data/login_tests.json
- run_tests.py
- README.md
- .gitignore

## Recorded Test Execution Results

| Test Case | Status | Duration |
|-----------|--------|----------|
| Valid login | PASS | 4.14 sec |
| Invalid password | PASS | 2.73 sec |
| Empty username | PASS | 2.80 sec |
| Empty password | PASS | 2.42 sec |
| Locked-out user | PASS | 2.53 sec |
| Invalid username | PASS | 2.45 sec |

Total Test Cases: 6

Passed: 6

Failed: 0

Errors: 0

Pass Percentage: 100%

Total Execution Duration: 17.07 seconds

Screenshots Generated: 6

Execution Reports Generated: 2

## Failure Detection Verification

An intentionally incorrect expected URL was used
to test assertion failure detection.

The developer confirmed completion of the experiment.

This experiment does not represent a genuine defect
in the SauceDemo application.

## Concepts Learned

- Object-oriented programming
- Reusable automation architecture
- Parameterized testing
- JSON data processing
- Dynamic action execution
- Exception handling
- Command-line arguments
- Execution status management
- CSV and JSON report generation
- Screenshot evidence collection
- Timestamp-based file management

## Challenges and Resolutions

### Missing JSON Test File

A FileNotFoundError occurred when attempting to execute
a JSON file that had not yet been created.

Resolution:
Created the temporary test file using an existing
JSON test case as a template.

### Excel Report Opening

CSV and JSON reports were generated successfully,
but the CSV report could not be opened in Excel.

Status:
Excel opening issue remains pending. Report files
were confirmed to exist.

## Future Evidence Management Requirements

- Unique project identifiers
- Unique execution run identifiers
- Defect identifiers
- Evidence identifiers
- Project-wise screenshot storage
- Multiple screenshots per defect
- Clickable evidence links in Excel reports
- Dashboard screenshot viewer
- Configurable screenshot capture modes
- Duplicate defect identification
- Before-and-after regression evidence comparison

## Next Day Objectives

- Develop an automatic website scanner.
- Identify web application elements dynamically.
- Extract element attributes and locators.
- Identify forms, buttons, links and input fields.
- Generate structured website scan results.
- Verify scanning across different authorized websites.
