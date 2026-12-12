from openpyxl.styles import (
    Font,
    PatternFill,
    Alignment,
    Border,
    Side
)

from openpyxl.utils import get_column_letter


class ExcelStyles:

    PRIMARY_COLOR = "17365D"
    SECONDARY_COLOR = "4472C4"
    WHITE = "FFFFFF"

    PASS_COLOR = "C6EFCE"
    PASS_FONT = "006100"

    FAIL_COLOR = "FFC7CE"
    FAIL_FONT = "9C0006"

    ERROR_COLOR = "FFEB9C"
    ERROR_FONT = "9C6500"

    ALTERNATE_COLOR = "F2F6FC"

    @staticmethod
    def safe_value(value):

        if value is None:
            return ""

        if isinstance(value, str):

            value = "".join(
                char for char in value
                if ord(char) >= 32
                or char in "\n\r\t"
            )

            if value.lstrip().startswith(
                ("=", "+", "-", "@")
            ):
                value = "'" + value

            return value[:32767]

        return value

    @classmethod
    def append_row(cls, worksheet, values):

        worksheet.append([
            cls.safe_value(value)
            for value in values
        ])

    @classmethod
    def style_header(cls, worksheet, row=1):

        for cell in worksheet[row]:

            cell.font = Font(
                name="Calibri",
                size=11,
                bold=True,
                color=cls.WHITE
            )

            cell.fill = PatternFill(
                fill_type="solid",
                fgColor=cls.PRIMARY_COLOR
            )

            cell.alignment = Alignment(
                horizontal="center",
                vertical="center",
                wrap_text=True
            )

        worksheet.row_dimensions[row].height = 30

    @classmethod
    def style_data_rows(cls, worksheet):

        thin_border = Side(
            style="thin",
            color="D9E2F3"
        )

        for row in worksheet.iter_rows(min_row=2):

            for cell in row:

                cell.font = Font(
                    name="Calibri",
                    size=11
                )

                cell.alignment = Alignment(
                    vertical="top",
                    wrap_text=True
                )

                cell.border = Border(
                    left=thin_border,
                    right=thin_border,
                    top=thin_border,
                    bottom=thin_border
                )

                if cell.row % 2 == 0:

                    cell.fill = PatternFill(
                        fill_type="solid",
                        fgColor=cls.ALTERNATE_COLOR
                    )

    @classmethod
    def style_status(cls, cell):

        status = str(cell.value).upper()

        colors = {
            "PASS": (
                cls.PASS_COLOR,
                cls.PASS_FONT
            ),
            "FAIL": (
                cls.FAIL_COLOR,
                cls.FAIL_FONT
            ),
            "ERROR": (
                cls.ERROR_COLOR,
                cls.ERROR_FONT
            ),
            "APPROVED": ("C6EFCE", "006100"),
            "REJECTED": ("FFC7CE", "9C0006"),
            "PENDING": ("FFEB9C", "9C6500"),
            "PENDING_REVIEW": ("FFEB9C", "9C6500"),
            "VERIFIED": ("C6EFCE", "006100"),
            "MISSING": ("FFEB9C", "9C6500"),
            "INVALID": ("FFC7CE", "9C0006"),
            "CLOSED": ("C6EFCE", "006100")
        }

        if status in colors:

            background, foreground = colors[status]

            cell.fill = PatternFill(
                fill_type="solid",
                fgColor=background
            )

            cell.font = Font(
                name="Calibri",
                bold=True,
                color=foreground
            )

            cell.alignment = Alignment(
                horizontal="center",
                vertical="center",
                wrap_text=True
            )

    @classmethod
    def style_priority(cls, cell):

        priority = str(cell.value).upper()

        colors = {
            "HIGH": ("FFC7CE", "9C0006"),
            "MEDIUM": ("FFEB9C", "9C6500"),
            "LOW": ("C6EFCE", "006100")
        }

        if priority in colors:

            background, foreground = colors[priority]

            cell.fill = PatternFill(
                fill_type="solid",
                fgColor=background
            )

            cell.font = Font(
                bold=True,
                color=foreground
            )

    @staticmethod
    def auto_adjust_columns(
        worksheet,
        min_width=12,
        max_width=60
    ):

        for column in worksheet.columns:

            max_length = 0

            column_letter = get_column_letter(
                column[0].column
            )

            for cell in column:

                if cell.value is not None:

                    lines = str(cell.value).splitlines()

                    length = max(
                        (len(line) for line in lines),
                        default=0
                    )

                    max_length = max(
                        max_length,
                        length
                    )

            worksheet.column_dimensions[
                column_letter
            ].width = min(
                max(max_length + 3, min_width),
                max_width
            )

    @classmethod
    def format_worksheet(
        cls,
        worksheet,
        status_columns=None,
        priority_columns=None
    ):

        cls.style_header(worksheet)

        cls.style_data_rows(worksheet)

        cls.auto_adjust_columns(worksheet)

        worksheet.freeze_panes = "A2"

        worksheet.auto_filter.ref = worksheet.dimensions

        worksheet.sheet_view.showGridLines = False

        for column in status_columns or []:

            for row in range(2, worksheet.max_row + 1):

                cls.style_status(
                    worksheet.cell(row=row, column=column)
                )

        for column in priority_columns or []:

            for row in range(2, worksheet.max_row + 1):

                cls.style_priority(
                    worksheet.cell(row=row, column=column)
                )