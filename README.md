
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

## Day 3 - Intelligent Website Scanner

BugPilot AI now supports automatic website element
identification, locator generation, form analysis
and validation attribute extraction.

### Implemented Features

- Automatic website scanning
- HTML element classification
- Primary and alternative locator generation
- Locator uniqueness verification
- Form structure extraction
- Required field detection
- Minimum and maximum length extraction
- Minimum and maximum value extraction
- Dropdown option extraction
- Enabled and disabled element detection
- Unique scan identifiers
- Structured JSON scan reports
- 17 supported browser automation actions
- Multiple application testing

### Supported Browser Actions

| Action | Description |
|---|---|
| navigate | Open a website |
| fill | Enter input data |
| click | Click an element |
| select | Select a dropdown option |
| check | Select checkbox or radio button |
| uncheck | Deselect checkbox |
| clear | Clear input field |
| press | Perform keyboard operation |
| assert_url | Verify URL |
| assert_text | Verify text |
| assert_visible | Verify visibility |
| assert_hidden | Verify hidden state |
| assert_enabled | Verify enabled state |
| assert_disabled | Verify disabled state |
| assert_value | Verify input value |
| assert_checked | Verify checked state |
| assert_unchecked | Verify unchecked state |

### Website Scanner Usage

```bash
python scan_website.py --url https://www.saucedemo.com/ --headed
```

### Local Registration Application

Start the local server:

```bash
python -m http.server 8000 --bind 127.0.0.1 --directory demo_apps
```

Scan the registration application:

```bash
python scan_website.py --url http://127.0.0.1:8000/registration.html --headed
```

Execute registration tests:

```bash
python run_tests.py --file test_data/registration_tests.json --headed
```

### Verified Test Execution Results

| Test Suite | Total | Passed | Failed | Duration |
|---|---:|---:|---:|---:|
| Registration JSON Tests | 4 | 4 | 0 | 21.06s |
| SauceDemo JSON Tests | 6 | 6 | 0 | 16.63s |
| Pytest Regression Tests | 10 | 10 | 0 | 15.00s |
| Total | 20 | 20 | 0 | 52.69s |

Overall Pass Percentage: 100%

The execution count includes overlapping test scenarios.

### Registration Scanner Results

- Total detected elements: 9
- Valid locators: 9
- Invalid locators: 0
- Locator coverage: 100%
- Input fields: 3
- Buttons: 2
- Dropdowns: 1
- Checkboxes: 1
- Radio buttons: 2
- Required attributes: 6
- Visible elements: 9
- Enabled elements: 8
- Forms: 1

### Current Limitations

- Scanner analyzes the loaded page only.
- Complex custom widgets may require additional actions.
- HTML validation attributes do not represent all business rules.
- AI-powered test generation is not yet implemented.
- Test cases are currently prepared manually in JSON.
- Production security controls are pending.
- Testing is restricted to authorized applications.

### Upcoming Development

- AI-powered test scenario generation
- AI-powered test case generation
- Boundary value analysis
- Equivalence partitioning
- Automated defect report generation
- Excel and PDF documentation
- Web dashboard and database integration
## AI-Powered Software Testing

BugPilot AI uses Google Gemini and Playwright to transform website information into structured software testing scenarios and executable test cases.

### AI Features

- Intelligent website scan preprocessing
- AI-powered test scenario generation
- Automated test case generation
- Positive and negative testing
- Boundary Value Analysis (BVA)
- Equivalence Partitioning (EP)
- Intelligent test data generation
- Scenario coverage analysis
- Human-in-the-loop approval
- Controlled browser automation
- Screenshot evidence collection
- JSON and CSV execution reports

### Testing Workflow

Website Scanning → Scan Preprocessing → AI Scenario Generation → Intelligent Test Data Generation → AI Test Case Generation → Coverage Analysis → Human Review → Approval Gate → Playwright Execution → Reports and Evidence

### Responsible AI Execution

AI-generated test cases must be reviewed and approved by a human tester before execution. The current prototype restricts AI-generated execution to the authorized local registration demo.
## Day 5 – Defect Management, Reporting and Traceability

### Implemented Features

- Automated test failure analysis and classification.
- AI-powered defect report generation.
- Rule-based severity and priority classification.
- Human review and approval of defect drafts.
- Screenshot evidence management with SHA-256 integrity verification during import.
- SQLite-based defect management system.
- Defect assignment, lifecycle management and audit history.
- Automated Excel report generation.
- Professional PDF report generation.
- Requirements Traceability Matrix (RTM).
- Requirement coverage and execution coverage analysis.
- Execution-aware defect traceability.
- Automated regression and RTM tests.

### Verified Demonstration Results

| Metric | Result |
|---|---:|
| Excel report worksheets | 6 |
| Total requirements | 10 |
| Mapped requirements | 6 |
| Uncovered requirements | 4 |
| Requirement coverage | 60% |
| Executed mapped test cases | 9 |
| Mapped test execution coverage | 100% |
| Requirements with passing mapped tests | 6 |
| Generated issue drafts | 2 |
| Rejected issue drafts | 2 |
| Confirmed application defects | 0 |

### Current Limitations

- Requirement mappings are manually defined.
- Requirement coverage does not guarantee complete functional coverage.
- Defect traceability requires matching execution provenance.
- PDF evidence integrity is not recalculated during export.
- SQLite is used for local development.
- Full regression and PDF verification results require confirmation.

### Upcoming Development

- FastAPI backend development.
- PostgreSQL database integration.
- REST API development.
- React frontend dashboard.
- User authentication and authorization.
- End-to-end platform integration.
- Deployment.
## Day 6 – FastAPI Backend Integration

BugPilot AI provides a REST API backend using FastAPI, enabling integration between the automation engine, generative AI modules, defect management system, reporting engines and future React frontend.

### Implemented API Modules

- Website scanning and element extraction
- AI-powered test scenario generation
- Automated test case and test data generation
- Test coverage analysis
- Human review and approval
- Test case correction
- Automated test execution
- Failure analysis and defect generation
- Defect classification and evidence management
- Defect lifecycle management and audit history
- Excel and PDF report generation
- Requirements Traceability Matrix (RTM)
- Secure filename validation for report downloads

### Backend Technologies

- FastAPI
- Uvicorn
- Pydantic
- SQLite
- Pytest
- HTTPX
- Swagger UI

### Start the Backend

```bash
python -m uvicorn backend.app.main:app --reload --host 127.0.0.1 --port 8001
```

### API Documentation

- Swagger UI: http://127.0.0.1:8001/docs
- ReDoc: http://127.0.0.1:8001/redoc
- OpenAPI: http://127.0.0.1:8001/openapi.json

### Automated API Testing

```bash
python -m pytest tests/test_api.py -v
```

The API test suite contains 21 smoke and validation tests covering request validation, error handling, defect retrieval and report download restrictions.

### Current Limitations

- PostgreSQL integration is planned.
- Authentication and role-based authorization are pending.
- RTM generation currently supports registration demo requirements.
- Complete positive workflow testing is pending verification.
- The platform is intended for authorized testing environments.
## Day 7 – PostgreSQL Integration and Database Management

### Implemented Features

- PostgreSQL database integration using SQLAlchemy and Psycopg.
- Relational database architecture with nine application tables.
- Migration of existing SQLite defect records to PostgreSQL.
- Project creation, management and archival.
- Database-driven dashboard statistics.
- Website scan, test scenario and test case persistence.
- Human approval workflow synchronization.
- Automated test execution result storage.
- Defect lifecycle management and audit history.
- Screenshot evidence management.
- PostgreSQL integration with FastAPI endpoints.
- Excel, PDF and requirement traceability report integration.
- Database schema version control using Alembic.
- Dedicated PostgreSQL testing database.

### Database Architecture

| Table | Purpose |
|---|---|
| projects | Project management |
| website_scans | Website scanning results |
| test_scenarios | AI-generated test scenarios |
| test_cases | Test cases and approval details |
| test_executions | Execution summaries |
| execution_results | Individual test results |
| defects | Defect management |
| defect_history | Defect lifecycle audit trail |
| evidence | Screenshot evidence metadata |

### Database Setup

1. Install PostgreSQL and pgAdmin 4.
2. Create the application database and database user.
3. Configure the private `.env` file using `.env.example`.
4. For a new, empty application database, initialize the schema using:

```bash
python -m alembic upgrade head
```

5. Verify database connectivity:

```bash
python check_database_connection.py
```

Existing databases require schema verification and a backup before establishing an Alembic baseline.

### Security

- Credentials are stored in a private environment file.
- Database backups and sensitive configuration files are excluded from Git.
- AI-generated test cases require human approval.
- Potential defects require human verification.
- PostgreSQL integration tests use a separate testing database.

### Current Limitations

- Production authentication and authorization are pending.
- Automatic AI persistence requires further end-to-end verification.
- Project-specific report isolation requires improvement.
- JSON and database persistence are not fully transactional.
- Full regression verification is pending.

### Next Phase

Day 8 focuses on React frontend development and building an interactive dashboard connected to the FastAPI backend.