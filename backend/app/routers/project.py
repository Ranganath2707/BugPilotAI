from fastapi import APIRouter, HTTPException

from backend.app.schemas.project import (
    ProjectCreate,
    ProjectUpdate,
    ProjectResponse
)

from database.repositories.project_repository import (
    ProjectRepository
)


router = APIRouter(
    prefix="/projects",
    tags=["Project Management"]
)

repository = ProjectRepository()


@router.post(
    "",
    response_model=ProjectResponse,
    status_code=201
)
def create_project(request: ProjectCreate):

    try:

        return repository.create_project(
            project_name=request.project_name,
            website_url=str(request.website_url),
            description=request.description
        )

    except ValueError as error:

        raise HTTPException(
            status_code=400,
            detail=str(error)
        )


@router.get(
    "",
    response_model=list[ProjectResponse]
)
def list_projects():

    return repository.get_all_projects()


@router.get(
    "/{project_id}",
    response_model=ProjectResponse
)
def get_project(project_id: int):

    project = repository.get_project(project_id)

    if project is None:

        raise HTTPException(
            status_code=404,
            detail="Project not found."
        )

    return project


@router.patch(
    "/{project_id}",
    response_model=ProjectResponse
)
def update_project(
    project_id: int,
    request: ProjectUpdate
):

    if repository.get_project(project_id) is None:

        raise HTTPException(
            status_code=404,
            detail="Project not found."
        )

    try:

        return repository.update_project(
            project_id=project_id,
            description=request.description,
            status=request.status
        )

    except ValueError as error:

        raise HTTPException(
            status_code=400,
            detail=str(error)
        )


@router.patch(
    "/{project_id}/archive",
    response_model=ProjectResponse
)
def archive_project(project_id: int):

    if repository.get_project(project_id) is None:

        raise HTTPException(
            status_code=404,
            detail="Project not found."
        )

    return repository.archive_project(project_id)