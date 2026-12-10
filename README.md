
# BugPilot AI

## Intelligent Software Testing and Documentation Platform

BugPilot AI is an AI-powered software testing platform
being developed to automate test scenario generation,
test case preparation, functional testing, defect reporting,
and software testing documentation.

The project aims to reduce manual testing effort through
Generative AI and a reusable browser automation engine.

## Project Objectives

- Automatically identify website elements.
- Generate test scenarios using Generative AI.
- Generate detailed test cases.
- Execute tests without writing individual automation scripts.
- Capture screenshots and testing evidence.
- Generate defect report drafts.
- Generate Excel and PDF testing reports.
- Provide a centralized testing analytics dashboard.

## Current Implemented Features

- Playwright browser automation.
- Automated login testing.
- Positive and negative test cases.
- Pytest integration.
- Headless browser execution.
- Failure screenshot and trace configuration.
- Automated pass and fail validation.

## Current Test Cases

| Test Case ID | Scenario | Status |
|---|---|---|
| TC_LOGIN_001 | Valid Login | Passed |
| TC_LOGIN_002 | Invalid Password | Passed |
| TC_LOGIN_003 | Empty Username | Passed |
| TC_LOGIN_004 | Empty Password | Passed |

## Initial Test Execution Results

- Total Test Cases: 4
- Passed: 4
- Failed: 0
- Pass Percentage: 100%
- Execution Time: 9.63 seconds
- Warnings: 1

## Technology Stack

### Currently Used

- Python
- Playwright
- Pytest
- Git
- GitHub

### Planned Technologies

- FastAPI
- React
- PostgreSQL
- Gemini API
- Pandas
- Openpyxl
- ReportLab
- Docker

## Installation

Create a virtual environment:

    python -m venv venv

Activate the virtual environment on Windows PowerShell:

    .\venv\Scripts\Activate.ps1

Install dependencies:

    python -m pip install -r requirements.txt

Install Chromium:

    python -m playwright install chromium

## Execute Test Cases

Run browser automation:

    python automation/first_test.py

Run login automation:

    python automation/login_test.py

Run all test cases:

    python -m pytest tests/ -v

Run tests with failure evidence:

    python -m pytest tests/ -v --screenshot only-on-failure --tracing retain-on-failure

## Future Development

- Dynamic test execution engine
- Automatic website scanning
- AI-powered test scenario generation
- AI-powered test case generation
- Requirement Traceability Matrix
- Automatic defect reporting
- Excel and PDF report generation
- Testing analytics dashboard
- REST API testing
- CI/CD integration
- Cloud deployment

## Project Status

Under active development.

## Responsible Usage

This platform is intended for authorized software testing
on applications owned by the tester or where explicit
testing permission has been granted.

## Developer

Ranganath

Information Science and Engineering
