# BugPilot AI - System Architecture

## Architecture Overview

BugPilot AI follows a layered architecture that separates
the user interface, REST APIs, AI generation, automation,
database management and reporting.

## Architecture Diagram

```mermaid
flowchart TD
    U[Software Tester] --> F[React and Tailwind CSS]
    F --> API[FastAPI REST API]
    API --> PM[Project Management]
    API --> WS[Website Scanner]
    API --> AI[AI Generation Engine]
    AI --> G[Google Gemini]
    AI --> HR[Human Review and Approval]
    HR --> EX[Playwright Execution Engine]
    EX --> FA[Failure Analyzer]
    FA --> DM[Defect Management]
    API --> DB[(PostgreSQL)]
    PM --> DB
    EX --> DB
    DM --> DB
    EX --> RE[Reporting Engine]
    DM --> RE
    RE --> DOC[Excel PDF JSON CSV]
    RE --> RTM[Requirements Traceability Matrix]
```

## Architectural Layers

### 1. Presentation Layer

React and Tailwind CSS provide an interactive interface
for managing projects, generating tests, reviewing results
and monitoring software quality.

### 2. Application Layer

FastAPI exposes REST endpoints connecting the frontend
with the testing engines and PostgreSQL database.

### 3. Artificial Intelligence Layer

Google Gemini assists with scenario generation, test data,
test cases and potential defect reports.

AI-generated content requires human verification.

### 4. Automation Layer

Playwright executes structured browser actions and
validates expected results against actual outcomes.

### 5. Data Persistence Layer

PostgreSQL stores project information, website scans,
test scenarios, test cases, executions, defects,
audit history and evidence metadata.

SQLAlchemy provides database access and Alembic
manages schema migrations.

### 6. Reporting Layer

Openpyxl generates Excel reports. ReportLab generates
PDF reports, while Matplotlib provides report charts.

The traceability engine maps predefined requirements
to test cases and execution outcomes.

## Testing Data Flow

Website Scan
    -> Element Extraction
    -> AI Scenario Generation
    -> Test Data Generation
    -> Test Case Generation
    -> Coverage Analysis
    -> Human Approval
    -> Playwright Execution
    -> Failure Analysis
    -> Defect Review
    -> Testing Reports

## Deployment Architecture

The compiled React application is served by FastAPI
through a single local Uvicorn server.

| Component | Address |
|---|---|
| Application | 127.0.0.1:8001 |
| REST API | 127.0.0.1:8001/api/v1 |
| Registration Demo | 127.0.0.1:8000 |
| PostgreSQL | 127.0.0.1:5432 |

## Security Design

- Human approval for AI-generated test execution.
- Human verification of potential defects.
- Database-backed execution ownership validation.
- Report filename and path restrictions.
- Evidence integrity verification during import.
- Private environment configuration.
- Localhost-only deployment.

## Known Limitations

Authentication and role-based authorization are pending.
RTM supports predefined test suites.
Complete cross-project isolation testing is pending.
Public cloud deployment is not yet verified.

