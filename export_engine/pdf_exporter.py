from export_engine.project_scope import resolve_execution_project

import json
from io import BytesIO
from pathlib import Path
from datetime import datetime
from xml.sax.saxutils import escape

import matplotlib

matplotlib.use("Agg")

import matplotlib.pyplot as plt

from PIL import Image as PILImage

from reportlab.lib.pagesizes import A4
from reportlab.platypus import (
    SimpleDocTemplate,
    Paragraph,
    Spacer,
    Table,
    Image,
    PageBreak
)

from export_engine.pdf_styles import PDFStyles
from database.repositories.defect_adapter import DefectAdapter as DefectRepository


class PDFExporter:

    def __init__(self):

        self.output_dir = Path("pdf_reports")

        self.output_dir.mkdir(
            parents=True,
            exist_ok=True
        )

        self.styles = PDFStyles.get_styles()

        self.repository = DefectRepository()

    @staticmethod
    def load_json(file_path):

        path = Path(file_path)

        if not path.is_file():
            raise FileNotFoundError(
                f"Report not found: {path}"
            )

        with open(path, "r", encoding="utf-8") as file:
            return json.load(file)

    def paragraph(self, value, style="ReportBody"):

        if value is None:
            value = "Not available"

        text = escape(str(value))

        text = text.replace("\n", "<br/>")

        return Paragraph(
            text,
            self.styles[style]
        )

    def create_table(self, headers, rows, widths):

        data = [[
            self.paragraph(header, "TableHeader")
            for header in headers
        ]]

        for row in rows:

            data.append([
                self.paragraph(value, "TableText")
                for value in row
            ])

        table = Table(
            data,
            colWidths=widths,
            repeatRows=1,
            splitInRow=1
        )

        table.setStyle(
            PDFStyles.get_table_style()
        )

        return table

    @staticmethod
    def calculate_summary(results):

        total = len(results)

        passed = sum(
            r.get("status") == "PASS"
            for r in results
        )

        failed = sum(
            r.get("status") == "FAIL"
            for r in results
        )

        errors = sum(
            r.get("status") == "ERROR"
            for r in results
        )

        other = total - passed - failed - errors

        duration = sum(
            float(r.get("duration_seconds") or 0)
            for r in results
        )

        return {
            "total": total,
            "passed": passed,
            "failed": failed,
            "errors": errors,
            "other": other,
            "pass_percentage": round(
                passed / total * 100, 2
            ) if total else 0,
            "duration": round(duration, 2)
        }

    def create_cover_page(self, story, execution):

        story.append(Spacer(1, 150))

        story.append(self.paragraph(
            "BUGPILOT AI",
            "CoverTitle"
        ))

        story.append(self.paragraph(
            "Software Testing Execution Report",
            "CoverSubtitle"
        ))

        story.append(Spacer(1, 25))

        story.append(self.paragraph(
            "Intelligent Software Testing and "
            "Documentation Platform",
            "CoverDetails"
        ))

        story.append(Spacer(1, 40))

        story.append(self.paragraph(
            "Generated On: " +
            datetime.now().strftime(
                "%d-%m-%Y %H:%M:%S"
            ),
            "CoverDetails"
        ))

        story.append(self.paragraph(
            "Project: " +
            execution.get(
                "project_name",
                "BugPilot AI"
            ),
            "CoverDetails"
        ))

        story.append(PageBreak())

    def create_execution_chart(self, summary):

        labels = [
            "Passed",
            "Failed",
            "Errors",
            "Other"
        ]

        values = [
            summary["passed"],
            summary["failed"],
            summary["errors"],
            summary["other"]
        ]

        colors = [
            "#28A745",
            "#DC3545",
            "#FFC107",
            "#808080"
        ]

        fig, ax = plt.subplots(
            figsize=(7, 3.5)
        )

        bars = ax.bar(
            labels,
            values,
            color=colors
        )

        ax.set_title(
            "Test Execution Status"
        )

        ax.set_ylabel(
            "Number of Test Cases"
        )

        ax.set_ylim(
            0,
            max(values + [1]) * 1.25
        )

        ax.bar_label(
            bars,
            padding=4
        )

        ax.spines["top"].set_visible(False)
        ax.spines["right"].set_visible(False)

        fig.tight_layout()

        buffer = BytesIO()

        fig.savefig(
            buffer,
            format="png",
            dpi=160,
            bbox_inches="tight"
        )

        plt.close(fig)

        buffer.seek(0)

        return Image(
            buffer,
            width=440,
            height=220
        )

    def create_summary_section(
        self,
        story,
        execution,
        summary
    ):

        story.append(self.paragraph(
            "1. Executive Summary",
            "SectionHeading"
        ))

        story.append(self.paragraph(
            "This report presents automated software "
            "testing results, execution statistics, "
            "defect review decisions and available "
            "screenshot evidence."
        ))

        rows = [
            ["Execution Date",
             execution.get("execution_date")],

            ["Source Test File",
             execution.get("source_file")],

            ["Total Test Cases",
             summary["total"]],

            ["Passed",
             summary["passed"]],

            ["Failed",
             summary["failed"]],

            ["Errors",
             summary["errors"]],

            ["Other Statuses",
             summary["other"]],

            ["Pass Percentage",
             f'{summary["pass_percentage"]}%'],

            ["Total Execution Duration",
             f'{summary["duration"]} seconds']
        ]

        story.append(self.create_table(
            ["Metric", "Value"],
            rows,
            [175, 315]
        ))

        story.append(Spacer(1, 15))

        story.append(self.paragraph(
            "2. Execution Analysis",
            "SectionHeading"
        ))

        if summary["total"]:

            story.append(
                self.create_execution_chart(summary)
            )

        else:

            story.append(self.paragraph(
                "No test execution records available."
            ))

        story.append(PageBreak())

    def create_test_results_section(
        self,
        story,
        results
    ):

        story.append(self.paragraph(
            "3. Detailed Test Execution Results",
            "SectionHeading"
        ))

        rows = []

        for result in results:

            rows.append([
                result.get("test_case_id"),
                result.get("scenario"),
                result.get("status"),
                result.get("duration_seconds")
            ])

        story.append(self.create_table(
            [
                "Test Case ID",
                "Scenario",
                "Status",
                "Seconds"
            ],
            rows,
            [95, 255, 70, 70]
        ))

        story.append(Spacer(1, 15))

        for result in results:

            story.append(self.paragraph(
                result.get(
                    "test_case_id",
                    "Unknown Test Case"
                ),
                "SubHeading"
            ))

            details = [
                ["Scenario",
                 result.get("scenario")],

                ["Priority",
                 result.get("priority")],

                ["Expected Result",
                 result.get("expected_result")],

                ["Actual Result",
                 result.get("actual_result")],

                ["Execution Status",
                 result.get("status")],

                ["Failed Step",
                 result.get("failed_step")],

                ["Failed Action",
                 result.get("failed_action")],

                ["Error Message",
                 result.get("error")]
            ]

            story.append(self.create_table(
                ["Field", "Details"],
                details,
                [130, 360]
            ))

            story.append(Spacer(1, 12))

        story.append(PageBreak())

    def create_defect_section(
        self,
        story,
        defects
    ):

        story.append(self.paragraph(
            "4. Defect Analysis",
            "SectionHeading"
        ))

        story.append(self.paragraph(
            "This section contains project-scoped issue drafts "
            "when project ownership is recorded. They may "
            "originate from different execution runs. "
            "A failed test does not automatically "
            "confirm an application defect."
        ))

        if not defects:

            story.append(self.paragraph(
                "No defect records available."
            ))

        for defect in defects:

            story.append(self.paragraph(
                defect.get("defect_id"),
                "SubHeading"
            ))

            details = [
                ["Title", defect.get("title")],

                ["Test Case ID",
                 defect.get("test_case_id")],

                ["Description",
                 defect.get("description")],

                ["Issue Type",
                 defect.get("issue_type")],

                ["Severity",
                 defect.get("severity")],

                ["Priority",
                 defect.get("priority")],

                ["Review Status",
                 defect.get("status")],

                ["Assigned To",
                 defect.get("assigned_to")],

                ["Expected Result",
                 defect.get("expected_result")],

                ["Actual Result",
                 defect.get("actual_result")],

                ["Possible Root Cause",
                 defect.get("possible_root_cause")],

                ["Recommendation",
                 defect.get("recommendation")],

                ["Reviewed By",
                 defect.get("reviewed_by")],

                ["Review Comments",
                 defect.get("review_comments")]
            ]

            story.append(self.create_table(
                ["Field", "Details"],
                details,
                [130, 360]
            ))

            story.append(Spacer(1, 15))

        story.append(PageBreak())

    def add_screenshot(self, story, file_path):

        if not file_path:

            story.append(self.paragraph(
                "Screenshot not available."
            ))

            return False

        path = Path(file_path).resolve()

        allowed_roots = [
            Path("screenshots").resolve(),
            Path("defect_evidence").resolve()
        ]

        if not any(
            path.is_relative_to(root)
            for root in allowed_roots
        ):

            story.append(self.paragraph(
                "Screenshot path is outside "
                "the approved evidence directories."
            ))

            return False

        if not path.is_file():

            story.append(self.paragraph(
                "Screenshot file is missing."
            ))

            return False

        try:

            with PILImage.open(path) as image:

                if image.format != "PNG":
                    raise ValueError(
                        "Only PNG evidence is supported"
                    )

                width, height = image.size

                image.verify()

            scale = min(
                470 / width,
                300 / height,
                1
            )

            story.append(Image(
                str(path),
                width=width * scale,
                height=height * scale
            ))

            story.append(self.paragraph(
                path.name,
                "ImageCaption"
            ))

            return True

        except Exception as error:

            story.append(self.paragraph(
                f"Unable to embed screenshot: {error}"
            ))

            return False

    def create_evidence_section(
        self,
        story,
        defects
    ):

        story.append(self.paragraph(
            "5. Screenshot Evidence",
            "SectionHeading"
        ))

        embedded = 0

        for defect in defects:

            evidence_records = (
                self.repository.get_evidence(
                    defect["defect_id"]
                )
            )

            for evidence in evidence_records:

                story.append(self.paragraph(
                    defect["defect_id"],
                    "SubHeading"
                ))

                rows = [
                    ["Evidence ID",
                     evidence.get("evidence_id")],

                    ["Test Case ID",
                     defect.get("test_case_id")],

                    ["Evidence Status",
                     evidence.get("evidence_status")],

                    ["Integrity Verified At Import",
                     evidence.get("integrity_verified")],

                    ["SHA256",
                     evidence.get("sha256")]
                ]

                story.append(self.create_table(
                    ["Field", "Details"],
                    rows,
                    [160, 330]
                ))

                story.append(Spacer(1, 12))

                if self.add_screenshot(
                    story,
                    evidence.get("file_path")
                ):

                    embedded += 1

                story.append(Spacer(1, 15))

        story.append(self.paragraph(
            f"Total embedded screenshots: {embedded}"
        ))

        story.append(PageBreak())

        return embedded

    def create_conclusion(
        self,
        story,
        summary,
        defects
    ):

        story.append(self.paragraph(
            "6. Conclusion and Recommendations",
            "SectionHeading"
        ))

        confirmed = sum(
            d.get("status") not in [
                "REJECTED",
                "PENDING_REVIEW"
            ]
            for d in defects
        )

        rejected = sum(
            d.get("status") == "REJECTED"
            for d in defects
        )

        story.append(self.paragraph(
            f'The selected execution report contains '
            f'{summary["total"]} test cases, with a '
            f'pass percentage of '
            f'{summary["pass_percentage"]}%.'
        ))

        story.append(self.paragraph(
            f"The included project defect records contain "
            f"{len(defects)} issue records, including "
            f"{confirmed} human-approved defects and "
            f"{rejected} rejected drafts."
        ))

        recommendations = [
            "Review failed test assertions.",
            "Investigate automation and locator errors.",
            "Verify expected results against requirements.",
            "Review AI-generated issue drafts manually.",
            "Perform regression testing after fixes.",
            "Maintain traceability between test cases "
            "and execution evidence."
        ]

        story.append(self.paragraph(
            "Recommendations",
            "SubHeading"
        ))

        for index, recommendation in enumerate(
            recommendations, 1
        ):

            story.append(self.paragraph(
                f"{index}. {recommendation}"
            ))

    def export(self, execution_file):

        execution = self.load_json(execution_file)

        results = execution.get("test_results")

        if not isinstance(results, list):

            raise ValueError(
                "Invalid execution report"
            )

        project_id = resolve_execution_project(execution)

        if type(project_id) is int and project_id > 0:
            defects = self.repository.list_defects(
                project_id=project_id
            )
        else:
            # Legacy execution without project ownership.
            # Never include unrelated project defects.
            defects = []

        summary = self.calculate_summary(results)

        timestamp = datetime.now().strftime(
            "%Y%m%d_%H%M%S_%f"
        )

        output_path = self.output_dir / (
            f"BugPilot_AI_Report_{timestamp}.pdf"
        )

        document = SimpleDocTemplate(
            str(output_path),
            pagesize=A4,
            rightMargin=45,
            leftMargin=45,
            topMargin=60,
            bottomMargin=60,
            title="BugPilot AI - Testing Report",
            author="BugPilot AI"
        )

        story = []

        self.create_cover_page(
            story,
            execution
        )

        self.create_summary_section(
            story,
            execution,
            summary
        )

        self.create_test_results_section(
            story,
            results
        )

        self.create_defect_section(
            story,
            defects
        )

        embedded = self.create_evidence_section(
            story,
            defects
        )

        self.create_conclusion(
            story,
            summary,
            defects
        )

        document.build(
            story,
            onFirstPage=PDFStyles.draw_header_footer,
            onLaterPages=PDFStyles.draw_header_footer
        )

        print(
            "Total Test Cases:",
            summary["total"]
        )

        print(
            "Pass Percentage:",
            summary["pass_percentage"]
        )

        print(
            "Issue Records:",
            len(defects)
        )

        print(
            "Embedded Screenshots:",
            embedded
        )

        return output_path

