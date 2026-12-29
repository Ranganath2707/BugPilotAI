
from sqlalchemy import select, func, or_

from database.models.project import Project
from database.models.website_scan import WebsiteScan
from database.models.test_scenario import TestScenario
from database.models.test_case import TestCase

from database.postgres_connection import SessionLocal


class TestCaseRepository:

    __test__ = False

    def _base_query(self):

        return (
            select(
                TestCase,
                TestScenario,
                WebsiteScan,
                Project
            )
            .select_from(TestCase)
            .join(
                TestScenario,
                TestCase.scenario_id == TestScenario.id
            )
            .join(
                WebsiteScan,
                TestScenario.scan_id == WebsiteScan.id
            )
            .join(
                Project,
                WebsiteScan.project_id == Project.id
            )
        )


    def _apply_filters(
        self,
        statement,
        project_id=None,
        generation_id=None,
        search=None,
        priority=None,
        test_type=None,
        approval_status=None,
        automation_supported=None
    ):

        if project_id is not None:

            statement = statement.where(
                Project.id == project_id
            )

        if generation_id:

            statement = statement.where(
                TestCase.generation_id == generation_id
            )

        if priority:

            statement = statement.where(
                TestCase.priority == priority
            )

        if test_type:

            statement = statement.where(
                TestCase.test_type == test_type
            )

        if approval_status:

            statement = statement.where(
                TestCase.approval_status == approval_status
            )

        if automation_supported is not None:

            statement = statement.where(
                TestCase.automation_supported
                == automation_supported
            )

        if search and search.strip():

            search_value = search.strip()

            statement = statement.where(
                or_(
                    TestCase.test_case_id.icontains(
                        search_value,
                        autoescape=True
                    ),
                    TestCase.title.icontains(
                        search_value,
                        autoescape=True
                    ),
                    TestScenario.scenario_id.icontains(
                        search_value,
                        autoescape=True
                    ),
                    TestScenario.title.icontains(
                        search_value,
                        autoescape=True
                    )
                )
            )

        return statement


    def _serialize(self, row, include_details=False):

        case, scenario, scan, project = row

        result = {
            "id": case.id,
            "test_case_id": case.test_case_id,
            "generation_id": case.generation_id,

            "scenario_id": scenario.scenario_id,
            "scenario_title": scenario.title,
            "scenario_generation_id": scenario.generation_id,

            "project_id": project.id,
            "project_name": project.project_name,

            "scan_id": scan.scan_id,
            "website_url": scan.website_url,

            "title": case.title,
            "test_type": case.test_type,
            "priority": case.priority,
            "technique": case.technique,

            "automation_supported": case.automation_supported,
            "approval_status": case.approval_status,
            "requires_review": case.requires_review,

            "created_at": case.created_at
        }

        if include_details:

            result.update({
                "preconditions": case.preconditions,
                "test_data": case.test_data,
                "manual_steps": case.manual_steps,
                "automation_steps": case.automation_steps,
                "expected_result": case.expected_result,

                "scenario_description": scenario.description,
                "expected_behavior": scenario.expected_behavior,

                "reviewed_by": case.reviewed_by,
                "review_comments": case.review_comments,
                "reviewed_at": case.reviewed_at
            })

        return result


    def get_test_cases(
        self,
        project_id=None,
        generation_id=None,
        search=None,
        priority=None,
        test_type=None,
        approval_status=None,
        automation_supported=None,
        page=1,
        page_size=20
    ):

        if page < 1:

            raise ValueError(
                "Page must be greater than zero."
            )

        if not 1 <= page_size <= 100:

            raise ValueError(
                "Page size must be between 1 and 100."
            )

        with SessionLocal() as db:

            statement = self._base_query()

            statement = self._apply_filters(
                statement,
                project_id=project_id,
                generation_id=generation_id,
                search=search,
                priority=priority,
                test_type=test_type,
                approval_status=approval_status,
                automation_supported=automation_supported
            )

            count_statement = select(
                func.count()
            ).select_from(
                statement.subquery()
            )

            total = db.scalar(count_statement) or 0

            offset = (page - 1) * page_size

            statement = (
                statement
                .order_by(
                    TestCase.created_at.desc(),
                    TestCase.id.desc()
                )
                .offset(offset)
                .limit(page_size)
            )

            rows = db.execute(statement).all()

            items = [
                self._serialize(row)
                for row in rows
            ]

            total_pages = (
                total + page_size - 1
            ) // page_size

            return {
                "items": items,
                "total": total,
                "page": page,
                "page_size": page_size,
                "total_pages": total_pages,
                "has_next": page < total_pages,
                "has_previous": page > 1
            }


    def get_test_case(self, case_id):

        with SessionLocal() as db:

            statement = self._base_query().where(
                TestCase.id == case_id
            )

            row = db.execute(
                statement
            ).one_or_none()

            if row is None:

                return None

            return self._serialize(
                row,
                include_details=True
            )


    def get_statistics(
        self,
        project_id=None,
        generation_id=None
    ):

        with SessionLocal() as db:

            statement = (
                select(
                    func.count(TestCase.id).label(
                        "total_test_cases"
                    ),

                    func.count(TestCase.id).filter(
                        TestCase.automation_supported.is_(True)
                    ).label("automation_ready"),

                    func.count(TestCase.id).filter(
                        TestCase.automation_supported.is_(False)
                    ).label("manual_only"),

                    func.count(TestCase.id).filter(
                        TestCase.approval_status == "PENDING"
                    ).label("pending_review"),

                    func.count(TestCase.id).filter(
                        TestCase.approval_status == "APPROVED"
                    ).label("approved"),

                    func.count(TestCase.id).filter(
                        TestCase.approval_status == "REJECTED"
                    ).label("rejected"),

                    func.count(TestCase.id).filter(
                        TestCase.test_type == "Positive"
                    ).label("positive"),

                    func.count(TestCase.id).filter(
                        TestCase.test_type == "Negative"
                    ).label("negative"),

                    func.count(TestCase.id).filter(
                        TestCase.priority == "High"
                    ).label("high_priority"),

                    func.count(TestCase.id).filter(
                        TestCase.priority == "Medium"
                    ).label("medium_priority"),

                    func.count(TestCase.id).filter(
                        TestCase.priority == "Low"
                    ).label("low_priority")
                )

                .select_from(TestCase)

                .join(
                    TestScenario,
                    TestCase.scenario_id == TestScenario.id
                )

                .join(
                    WebsiteScan,
                    TestScenario.scan_id == WebsiteScan.id
                )

                .join(
                    Project,
                    WebsiteScan.project_id == Project.id
                )
            )

            statement = self._apply_filters(
                statement,
                project_id=project_id,
                generation_id=generation_id
            )

            row = db.execute(
                statement
            ).mappings().one()

            result = dict(row)

            total = result["total_test_cases"]

            result["automation_percentage"] = (
                round(
                    result["automation_ready"] / total * 100,
                    2
                )
                if total else 0.0
            )

            return result
