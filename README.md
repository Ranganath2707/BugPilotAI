# BugPilot AI

### Intelligent Software Testing and Documentation Platform

![Python](https://img.shields.io/badge/Python-3.13-blue)
![React](https://img.shields.io/badge/React-19-blue)
![FastAPI](https://img.shields.io/badge/FastAPI-Backend-green)
![PostgreSQL](https://img.shields.io/badge/PostgreSQL-Database-blue)
![Tests](https://img.shields.io/badge/Regression-84%20Passed-green)

## Overview

BugPilot AI is an AI-powered software testing platform that
integrates manual testing, intelligent test generation,
browser automation, defect management, requirement
traceability and automated documentation.

The platform assists testers throughout the Software
Testing Life Cycle (STLC).

## Key Features

- Centralized testing dashboard
- Project management
- Intelligent website scanning
- AI-powered test scenario generation
- Automated test case and test data generation
- Boundary Value Analysis and Equivalence Partitioning
- Human review, correction and approval
- Playwright browser automation
- Automatic screenshot evidence
- AI-assisted defect reporting
- Defect lifecycle and audit history
- Requirements Traceability Matrix
- Excel, PDF, JSON and CSV reports
- PostgreSQL database integration
- Local production deployment

## System Architecture

```mermaid
flowchart TD
    U[Software Tester] --> F[React Frontend]
    F --> B[FastAPI Backend]
    B --> S[Website Scanner]
    S --> A[AI Generation Engine]
    A --> G[Gemini API]
    A --> R[Human Review and Approval]
    R --> E[Playwright Execution]
    E --> D[Defect Management]
    B --> P[(PostgreSQL)]
    E --> P
    D --> P
    E --> X[Reporting Engine]
    D --> X
    X --> O[Excel PDF JSON CSV RTM]
```

## Technology Stack

| Technology | Purpose |
|---|---|
| Python | Backend and automation |
| React | User interface |
| Tailwind CSS | Interface styling |
| FastAPI | REST APIs |
| Gemini API | AI-powered generation |
| Playwright | Browser automation |
| Pytest | Regression testing |
| PostgreSQL | Database |
| SQLAlchemy | ORM |
| Alembic | Database migrations |
| Openpyxl | Excel reports |
| ReportLab | PDF reports |
| Recharts | Dashboard visualization |
| Matplotlib | Report charts |
| Git and GitHub | Version control |

## Testing Workflow

1. Create a testing project.
2. Scan an authorized website.
3. Generate test scenarios using AI.
4. Generate test data and test cases.
5. Review and approve test cases.
6. Execute approved automation.
7. Capture results and screenshot evidence.
8. Analyze failed tests.
9. Generate potential defect reports.
10. Review and manage defects.
11. Generate traceability and testing documentation.

## Project Structure

```text
BugPilotAI/
|-- ai_engine/
|-- backend/
|-- core/
|-- database/
|-- defect_engine/
|-- demo_apps/
|-- export_engine/
|-- frontend/
|-- migrations/
|-- scanner/
|-- tests/
|-- test_data/
|-- traceability_engine/
|-- docs/
|-- requirements.txt
|-- start_bugpilot.ps1
|-- README.md
```

## Database Architecture

| Table | Purpose |
|---|---|
| projects | Project management |
| website_scans | Website scan results |
| test_scenarios | Testing scenarios |
| test_cases | Test cases and approval |
| test_executions | Execution summaries |
| execution_results | Individual test results |
| defects | Defect management |
| defect_history | Defect audit history |
| evidence | Screenshot metadata |

## Installation

Clone the repository:

```powershell
git clone https://github.com/Ranganath2707/BugPilotAI.git
cd BugPilotAI
```

Install Python dependencies:

```powershell
python -m venv venv
.\venv\Scripts\Activate.ps1
python -m pip install -r requirements.txt
python -m playwright install chromium
```

Configure environment variables:

```powershell
Copy-Item .env.example .env
```

Configure PostgreSQL credentials and Gemini API credentials
in the private environment file.

Create the application database and database user using pgAdmin.
For a new empty database, initialize the schema:

```powershell
python -m alembic upgrade head
```

Build the frontend:

```powershell
cd frontend
npm ci
npm run build
cd ..
```

## Start Application

Ensure PostgreSQL is running and ports 8000 and 8001 are free.

```powershell
.\start_bugpilot.ps1
```

## Application URLs

| Service | URL |
|---|---|
| Dashboard | http://127.0.0.1:8001/ |
| Swagger API | http://127.0.0.1:8001/docs |
| Health API | http://127.0.0.1:8001/api/v1/health |
| Registration Demo | http://127.0.0.1:8000/registration.html |

## Automated Testing

```powershell
python -m pytest tests/ -q --tb=short
```

Integration tests require a separate PostgreSQL testing database.
External browser tests require access to SauceDemo.

## Verified Testing Results

| Metric | Result |
|---|---|
| Automated regression tests | 84 |
| Passed | 84 |
| Failed | 0 |
| Regression pass rate | 100% |
| Frontend lint errors | 0 |
| Frontend lint warnings | 0 |
| Production build | Successful |
| Production HTTP smoke tests | 12/12 passed |

These results represent recorded local testing runs,
not complete functional or security coverage.

## Security and Responsible AI

- Human approval before AI-generated test execution.
- Human verification of potential application defects.
- Private environment configuration.
- Report path and filename validation.
- Database-backed execution ownership checks.
- Screenshot evidence integrity verification during import.

## Current Limitations

- AI-generated execution is restricted to the authorized
  local registration demonstration application.
- RTM supports predefined requirement mappings.
- Cross-project reporting isolation requires additional testing.
- JSON and database persistence are not fully transactional.
- Public authentication and authorization are pending.
- Public cloud deployment has not been verified.

## Future Enhancements

- Role-based authentication
- Generalized requirement traceability
- Docker deployment
- CI/CD integration
- API automation testing
- Cross-browser testing
- Scheduled regression execution
- Secure cloud deployment

## Developer

**Ranganath**

Information Science and Engineering

Maharaja Institute of Technology Mysore

GitHub: https://github.com/Ranganath2707

## Project Status

Core modules implemented and locally deployed.

Development history: [Development Log](docs/development_log.md)

[System Architecture Documentation](docs/architecture.md)

## Application Screenshots

### 1. Analytics Dashboard
![Dashboard](docs/images/dashboard.png)

### 2. Project Management
![Projects](docs/images/projects.png)

### 3. Intelligent Website Scanner
![Scanner](docs/images/scanner.png)

### 4. AI-Powered Test Generation
![AI Generation](docs/images/ai-generation.png)

### 5. Test Case Management
![Test Cases](docs/images/test-cases.png)

### 6. Review and Approval
![Review](docs/images/review.png)

### 7. Automated Test Execution
![Execution](docs/images/execution.png)

### 8. Defect Management
![Defects](docs/images/defects.png)

### 9. Requirements Traceability Matrix
![Traceability](docs/images/traceability.png)

### 10. Testing Reports
![Reports](docs/images/reports.png)

