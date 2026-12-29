from fastapi import FastAPI

from backend.app.config.settings import settings

from backend.app.routers import (
    health,
    scanner,
    ai,
    coverage,
    review,
    correction,
    execution,
    defect,
    report,
    project,
    dashboard,
    test_case
)


app = FastAPI(
    title=settings.APP_NAME,
    description=settings.APP_DESCRIPTION,
    version=settings.APP_VERSION
)


app.include_router(
    health.router,
    prefix=settings.API_PREFIX
)

app.include_router(
    project.router,
    prefix=settings.API_PREFIX
)

app.include_router(
    dashboard.router,
    prefix=settings.API_PREFIX
)

app.include_router(
    scanner.router,
    prefix=settings.API_PREFIX
)

app.include_router(
    ai.router,
    prefix=settings.API_PREFIX
)

app.include_router(
    coverage.router,
    prefix=settings.API_PREFIX
)

app.include_router(
    review.router,
    prefix=settings.API_PREFIX
)

app.include_router(
    correction.router,
    prefix=settings.API_PREFIX
)

app.include_router(
    execution.router,
    prefix=settings.API_PREFIX
)

app.include_router(
    defect.router,
    prefix=settings.API_PREFIX
)

app.include_router(
    report.router,
    prefix=settings.API_PREFIX
)
app.include_router(
    test_case.router,
    prefix=settings.API_PREFIX
)


@app.get("/", tags=["Home"])
def home():

    return {
        "message": "Welcome to BugPilot AI",
        "application": settings.APP_NAME,
        "version": settings.APP_VERSION,
        "status": "running",
        "documentation": "/docs",
        "health_check": "/api/v1/health"
    }