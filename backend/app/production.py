from pathlib import Path

from fastapi import HTTPException
from fastapi.responses import FileResponse
from fastapi.staticfiles import StaticFiles

from backend.app.main import app


PROJECT_ROOT = Path(__file__).resolve().parents[2]

FRONTEND_DIST = (
    PROJECT_ROOT / "frontend" / "dist"
).resolve()

INDEX_FILE = FRONTEND_DIST / "index.html"

if not INDEX_FILE.is_file():
    raise RuntimeError(
        "Frontend build missing. Run npm run build first."
    )


app.mount(
    "/assets",
    StaticFiles(directory=FRONTEND_DIST / "assets"),
    name="frontend-assets"
)


# Replace the backend welcome route in production only.
app.router.routes[:] = [
    route for route in app.router.routes
    if not (
        getattr(route, "path", None) == "/"
        and getattr(route, "name", None) == "home"
    )
]


@app.get("/", include_in_schema=False)
@app.get("/app", include_in_schema=False)
def frontend_home():
    return FileResponse(INDEX_FILE)


@app.get("/{full_path:path}", include_in_schema=False)
def frontend_routes(full_path: str):

    if full_path == "api" or full_path.startswith("api/"):
        raise HTTPException(
            status_code=404,
            detail="API endpoint not found"
        )

    requested_file = (
        FRONTEND_DIST / full_path
    ).resolve()

    if not requested_file.is_relative_to(FRONTEND_DIST):
        raise HTTPException(
            status_code=404,
            detail="File not found"
        )

    if requested_file.is_file():
        return FileResponse(requested_file)

    if Path(full_path).suffix:
        raise HTTPException(
            status_code=404,
            detail="File not found"
        )

    return FileResponse(INDEX_FILE)

