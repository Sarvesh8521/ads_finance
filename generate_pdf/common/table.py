from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib import colors
from reportlab.platypus import Paragraph, Table, TableStyle
from generate_pdf.common.page import border_margin, height
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.pdfbase.pdfmetrics import registerFontFamily

pdfmetrics.registerFont(TTFont("NotoSans", "NotoSans-Regular.ttf"))
pdfmetrics.registerFont(TTFont("NotoSans-Bold", "NotoSans-Bold.ttf"))

registerFontFamily(
    "NotoSans",
    normal="NotoSans",
    bold="NotoSans-Bold",
)


def get_pdf_table_data(body, horizontal_alignments, bold):
    styles = getSampleStyleSheet()
    table_text_style = ParagraphStyle(
        "TableText",
        parent=styles["Normal"],
        fontName="NotoSans",
        fontSize=8,
        leading=10,
        wordWrap='LTR',
    )

    table_data = []
    for row_idx, row in enumerate(body):
        row_data = []
        for col_idx, cell in enumerate(row):
            cell_value = str(cell)
            align = horizontal_alignments[col_idx]
            is_bold = bold[col_idx] if col_idx < len(bold) else False
            para_text = (f'<para alignment="{align}"><b>{cell_value}</b></para>' if is_bold
                         else f'<para alignment="{align}">{cell_value}</para>')
            row_data.append(Paragraph(para_text, table_text_style))
        table_data.append(row_data)

    return table_data


def create_table(table_data, col_widths, border_data, apply_header_style=True):

    table = Table(table_data, colWidths=col_widths, repeatRows=1)

    style_commands = [
        ("BOX", (0, 0), (-1, -1), 1, colors.black),
        ("GRID", (0, 0), (-1, -1), 1, colors.black),
        ("VALIGN", (0, 0), (-1, -1), "MIDDLE"),
        ("ALIGN", (0, 0), (-1, -1), "CENTER"),
    ]

    if apply_header_style:
        style_commands.extend([
            ("FONTNAME", (0, 0), (-1, 0), "Helvetica-Bold"),
            ("BACKGROUND", (0, 0), (-1, 0), colors.lightgrey),
        ])


    #Handle optional column merging
    for row_idx, structure in enumerate(border_data):
        col_start = 0
        for span in structure:
            if span == 2:
                style_commands.append(("SPAN", (col_start, row_idx), (col_start + 1, row_idx)))
            col_start += span

    #Total block
    num_total_rows = sum(1 for row in border_data if row == [2, 1])
    if num_total_rows > 0:
        style_commands.extend([
            ("LINEABOVE", (0, -num_total_rows), (-1, -num_total_rows), 1, colors.black),
            ("LINEBELOW", (0, -3), (-1, -3), 1, colors.black),
            ("LINEBELOW", (0, -2), (-1, -2), 1, colors.black),
            ("LINEBELOW", (0, -1), (-1, -1), 1, colors.black),
            ("LINEAFTER", (1, -num_total_rows), (1, -1), 1, colors.black),
            ("LINEAFTER", (2, -num_total_rows), (2, -1), 1, colors.black),
            ("FONTNAME", (1, -num_total_rows), (1, -1), "Helvetica-Bold"),
        ])

    table.setStyle(TableStyle(style_commands))
    return table


def draw_table(c, start_y, table_rows, col_widths, border_data, has_header):
    test_data = table_rows[:2]
    test_table = create_table(
        test_data,
        col_widths,
        border_data=[border_data] * len(test_data)
    )

    w, h = test_table.wrap(0, 0)

    if start_y - h < border_margin and has_header:
        c.showPage()
        c.setFont("Helvetica-Bold", 9)
        start_y = height - border_margin - 20

    current_y = start_y

    for row_no, table_row in enumerate(table_rows):
        table = create_table(
            [table_row],
            col_widths,
            border_data=[border_data],
            apply_header_style=has_header and (True if row_no == 0 else False)
        )

        w, h = table.wrap(0, 0)
        if current_y - h < border_margin:
            c.showPage()
            c.setFont("Helvetica-Bold", 9)
            current_y = height - border_margin - 20
        table.drawOn(c, border_margin, current_y - h)
        current_y -= h
    return current_y


