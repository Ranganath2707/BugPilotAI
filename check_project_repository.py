from uuid import uuid4

from database.repositories.project_repository import (
    ProjectRepository
)


def main():

    repository = ProjectRepository()

    print("=" * 60)
    print("BugPilot AI - Project Management Test")
    print("=" * 60)

    project_name = f"Registration Testing {uuid4().hex[:8]}"

    # CREATE

    project = repository.create_project(
        project_name=project_name,
        website_url=(
            "http://127.0.0.1:8000/registration.html"
        ),
        description="Registration module testing"
    )

    project_id = project.id

    print("\n1. Project created successfully")
    print(f"Project ID: {project_id}")
    print(f"Project Name: {project.project_name}")
    print(f"Status: {project.status}")

    assert project.status == "ACTIVE"

    # READ

    project = repository.get_project(project_id)

    assert project is not None

    print("\n2. Project retrieved successfully")
    print(f"Website: {project.website_url}")

    # UPDATE

    updated_project = repository.update_project(
        project_id=project_id,
        description="Manual and automated registration testing"
    )

    assert updated_project.description == (
        "Manual and automated registration testing"
    )

    print("\n3. Project updated successfully")
    print(updated_project.description)

    # LIST

    projects = repository.get_all_projects()

    print("\n4. Available projects")

    for item in projects:

        print(
            f"ID: {item.id} | "
            f"Name: {item.project_name} | "
            f"Status: {item.status}"
        )

    # DUPLICATE VALIDATION

    try:

        repository.create_project(
            project_name=project_name,
            website_url=project.website_url
        )

    except ValueError:

        print("\n5. Duplicate project rejected successfully")

    else:

        raise AssertionError(
            "Duplicate project was not rejected."
        )

    # ARCHIVE

    archived_project = repository.archive_project(
        project_id
    )

    assert archived_project.status == "ARCHIVED"

    print("\n6. Project archived successfully")
    print(f"Status: {archived_project.status}")

    print("\nAll project management checks passed.")


if __name__ == "__main__":

    main()