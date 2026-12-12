from reportlab.lib import colors
from reportlab.lib.styles import (
    getSampleStyleSheet,
    ParagraphStyle
)
from reportlab.lib.enums import TA_CENTER, TA_LEFT
from reportlab.platypus import TableStyle
from reportlab.lib.pagesizes import A4


class PDFStyles:

    PRIMARY = colors.HexColor("#17365D")
    SECONDARY = colors.HexColor("#4472C4")
    LIGHT_BLUE = colors.HexColor("#F2F6FC")

    PASS_COLOR = colors.HexColor("#006100")
    FAIL_COLOR = colors.HexColor("#9C0006")
    ERROR_COLOR = colors.HexColor("#9C6500")

    TEXT_COLOR = colors.HexColor("#333333")

    @classmethod
    def get_styles(cls):

        styles = getSampleStyleSheet()

        styles.add(ParagraphStyle(
            name="CoverTitle",
            fontName="Helvetica-Bold",
            fontSize=32,
            leading=40,
            textColor=cls.PRIMARY,
            alignment=TA_CENTER,
            spaceAfter=20
        ))

        styles.add(ParagraphStyle(
            name="CoverSubtitle",
            fontName="Helvetica",
            fontSize=18,
            leading=24,
            alignment=TA_CENTER,
            textColor=cls.SECONDARY,
            spaceAfter=15
        ))

        styles.add(ParagraphStyle(
            name="CoverDetails",
            fontName="Helvetica",
            fontSize=12,
            leading=20,
            alignment=TA_CENTER,
            textColor=cls.TEXT_COLOR
        ))

        styles.add(ParagraphStyle(
            name="SectionHeading",
            fontName="Helvetica-Bold",
            fontSize=18,
            leading=24,
            textColor=cls.PRIMARY,
            spaceBefore=15,
            spaceAfter=12,
            keepWithNext=True
        ))

        styles.add(ParagraphStyle(
            name="SubHeading",
            fontName="Helvetica-Bold",
            fontSize=13,
            leading=18,
            textColor=cls.SECONDARY,
            spaceBefore=10,
            spaceAfter=8,
            keepWithNext=True
        ))

        styles.add(ParagraphStyle(
            name="ReportBody",
            fontName="Helvetica",
            fontSize=10,
            leading=15,
            alignment=TA_LEFT,
            textColor=cls.TEXT_COLOR,
            spaceAfter=8
        ))

        styles.add(ParagraphStyle(
            name="TableText",
            fontName="Helvetica",
            fontSize=9,
            leading=12,
            textColor=cls.TEXT_COLOR
        ))

        styles.add(ParagraphStyle(
            name="TableHeader",
            fontName="Helvetica-Bold",
            fontSize=9,
            leading=12,
            textColor=colors.white
        ))

        styles.add(ParagraphStyle(
            name="ImageCaption",
            fontName="Helvetica-Oblique",
            fontSize=9,
            leading=12,
            alignment=TA_CENTER,
            textColor=colors.grey,
            spaceAfter=12
        ))

        return styles

    @classmethod
    def get_table_style(cls):

        return TableStyle([
            ("BACKGROUND", (0, 0), (-1, 0), cls.PRIMARY),
            ("TEXTCOLOR", (0, 0), (-1, 0), colors.white),

            ("FONTNAME", (0, 0), (-1, 0), "Helvetica-Bold"),
            ("FONTNAME", (0, 1), (-1, -1), "Helvetica"),

            ("FONTSIZE", (0, 0), (-1, -1), 9),

            ("VALIGN", (0, 0), (-1, -1), "TOP"),

            ("TOPPADDING", (0, 0), (-1, -1), 8),
            ("BOTTOMPADDING", (0, 0), (-1, -1), 8),

            ("LEFTPADDING", (0, 0), (-1, -1), 7),
            ("RIGHTPADDING", (0, 0), (-1, -1), 7),

            ("ROWBACKGROUNDS", (0, 1), (-1, -1), [
                colors.white,
                cls.LIGHT_BLUE
            ]),

            ("GRID", (0, 0), (-1, -1), 0.5,
             colors.HexColor("#D9E2F3"))
        ])

    @classmethod
    def get_status_color(cls, status):

        status = str(status).upper()

        status_colors = {
            "PASS": cls.PASS_COLOR,
            "FAIL": cls.FAIL_COLOR,
            "ERROR": cls.ERROR_COLOR,
            "APPROVED": cls.PASS_COLOR,
            "REJECTED": cls.FAIL_COLOR,
            "PENDING_REVIEW": cls.ERROR_COLOR,
            "VERIFIED": cls.PASS_COLOR,
            "INVALID": cls.FAIL_COLOR
        }

        return status_colors.get(
            status,
            cls.TEXT_COLOR
        )

    @classmethod
    def draw_header_footer(cls, canvas, doc):

        canvas.saveState()

        width, height = A4

        if doc.page > 1:

            canvas.setFont("Helvetica-Bold", 10)
            canvas.setFillColor(cls.PRIMARY)

            canvas.drawString(
                40,
                height - 30,
                "BUGPILOT AI"
            )

            canvas.setFont("Helvetica", 9)

            canvas.drawRightString(
                width - 40,
                height - 30,
                "Software Testing Report"
            )

            canvas.setStrokeColor(cls.SECONDARY)

            canvas.line(
                40,
                height - 38,
                width - 40,
                height - 38
            )

        canvas.setStrokeColor(cls.SECONDARY)

        canvas.line(
            40,
            42,
            width - 40,
            42
        )

        canvas.setFont("Helvetica", 8)
        canvas.setFillColor(colors.grey)

        canvas.drawString(
            40,
            28,
            "Generated by BugPilot AI"
        )

        canvas.drawRightString(
            width - 40,
            28,
            f"Page {doc.page}"
        )

        canvas.restoreState()