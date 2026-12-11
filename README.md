
# BugPilot AI

## Intelligent Software Testing and Documentation Platform

BugPilot AI is an AI-powered software testing platform
under development, designed to automate test case
generation, test execution, evidence collection,
defect reporting and software testing documentation.

## Problem Statement

Manual software testing requires significant time
and effort to prepare test scenarios, write test cases,
execute tests, capture screenshots and maintain
testing documentation.

BugPilot AI aims to reduce repetitive testing activities
through reusable automation, intelligent test generation
and automated documentation.

## Project Objectives

- Automate test scenario and test case generation.
- Execute web application tests dynamically.
- Reduce repetitive manual testing activities.
- Automatically capture testing evidence.
- Generate structured execution reports.
- Assist testers with defect identification and reporting.
- Provide centralized testing analytics.

## Current Features

- Playwright browser automation
- Reusable browser management
- Reusable browser actions
- Parameterized testing using Pytest
- JSON-based test case definitions
- Dynamic test execution engine
- Test case validation
- Headed and headless execution
- Automatic PASS, FAIL and ERROR identification
- Execution duration tracking
- Failed step and action identification
- Automatic screenshot evidence
- Timestamp-based evidence filenames
- JSON execution reports
- CSV execution reports
- Command-line test file selection

## Current Technology Stack

| Technology | Purpose |
|------------|---------|
| Python | Core programming language |
| Playwright | Browser automation |
| Pytest | Automated testing |
| JSON | Test case definitions |
| CSV | Execution report export |
| Git | Version control |
| GitHub | Source code management |

## Planned Technology Stack

- FastAPI
- React
- Tailwind CSS
- PostgreSQL
- Gemini API
- Pandas
- Openpyxl
- ReportLab
- Docker
- GitHub Actions

## Project Structure

    BugPilotAI/
    ├── automation/
    │   ├── first_test.py
    │   └── login_test.py
    ├── core/
    │   ├── browser_manager.py
    │   ├── actions.py
    │   ├── engine.py
    │   └── reporter.py
    ├── tests/
    │   ├── test_login.py
    │   └── test_parameterized_login.py
    ├── test_data/
    │   └── login_tests.json
    ├── screenshots/
    ├── reports/
    ├── docs/
    │   └── development_log.md
    ├── run_tests.py
    ├── requirements.txt
    ├── .gitignore
    └── README.md

Generated screenshots and reports are stored locally
and excluded from version control.

## Installation

Create a virtual environment:

    python -m venv venv

Activate the virtual environment on Windows:

    .\venv\Scripts\Activate.ps1

Install dependencies:

    python -m pip install -r requirements.txt

Install Playwright Chromium:

    python -m playwright install chromium

## Usage

Run dynamic test cases:

    python run_tests.py

Run with a visible browser:

    python run_tests.py --headed

Execute a specific JSON test file:

    python run_tests.py --file test_data/login_tests.json

Execute Pytest regression tests:

    python -m pytest tests/ -v

## Supported Dynamic Actions

| Action | Description |
|--------|-------------|
| navigate | Navigate to a website |
| fill | Enter input values |
| click | Click an element |
| assert_url | Verify the current URL |
| assert_text | Verify element text |

## Latest Recorded Execution Results

Application: SauceDemo

Module: Login

| Metric | Result |
|--------|--------|
| Total test cases | 6 |
| Passed | 6 |
| Failed | 0 |
| Errors | 0 |
| Pass percentage | 100% |
| Execution duration | 17.07 seconds |
| Screenshots generated | 6 |
| Reports generated | 2 |

These results represent one recorded execution.
Execution duration may vary between runs.

## Execution Reports

BugPilot AI automatically generates:

- JSON execution reports
- CSV execution reports
- Screenshot evidence

Reports include test case IDs, scenarios, expected
results, execution outcomes, status, duration,
failed steps, failed actions and screenshot paths.

## Development Roadmap

- [x] Project setup
- [x] Browser automation
- [x] Parameterized testing
- [x] Dynamic execution engine
- [x] JSON-based test execution
- [x] Structured execution reports
- [x] Automatic screenshot evidence
- [ ] Automatic website scanner
- [ ] AI test scenario generation
- [ ] AI test case generation
- [ ] Backend API development
- [ ] PostgreSQL integration
- [ ] Automatic defect report generation
- [ ] Defect and screenshot mapping
- [ ] Professional Excel and PDF reports
- [ ] React dashboard
- [ ] CI/CD integration
- [ ] Deployment

## Current Limitations

The current version executes manually prepared JSON
test cases using five supported browser actions.

Automatic website scanning, AI test generation and
defect management are not yet implemented.

Only trusted test definitions and authorized
web applications should be used.

## Developer

Ranganath

Information Science and Engineering

Maharaja Institute of Technology Mysore

## Project Status

Under Active Development
