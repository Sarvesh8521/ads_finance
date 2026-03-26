from generate_pdf.common.page import width, height, border_margin
from generate_pdf.common.text_lines import wrap_text_lines
from .tnc import terms_and_conditions


def draw_estimate_tnc(c, start_y):
    space_above_line = 0
    space_below_line = 20
    line_gap = 8
    title_gap = 14
    note_gap = 14
    line_height = 12
    padding_bottom = 10

    max_width = width - (2 * border_margin)
    current_y = start_y - space_above_line

    # ===== CHECK: line + title + note + 1 point =====
    min_required = line_gap + title_gap + note_gap + line_height*2

    if current_y - min_required < border_margin:
        c.showPage()
        c.setFont("Helvetica-Bold", 9)
        current_y = height - border_margin - 20

    # ===== HORIZONTAL LINE =====
    c.setLineWidth(1)
    c.line(border_margin, current_y, width - border_margin, current_y)
    current_y -= space_below_line

    # ===== TITLE =====
    c.setFont("Helvetica-Bold", 10)
    c.drawCentredString(width / 2, current_y, "Terms & Conditions")
    current_y -= title_gap

    # ===== NOTE =====
    c.setFont("Helvetica-Bold", 9)
    c.drawString(border_margin, current_y, "Note:")
    current_y -= note_gap

    c.setFont("Helvetica-Bold", 9)

    # ===== TERMS =====
    for idx, term in enumerate(terms_and_conditions, 1):
        wrapped_lines = wrap_text_lines(
            c,
            [term],
            max_width - 20,
            font_name="Helvetica-Bold",
            font_size=9
        )

        required_height = len(wrapped_lines) * line_height

        if current_y - required_height < border_margin:
            c.showPage()
            c.setFont("Helvetica-Bold", 9)
            current_y = height - border_margin - 20

        number_x = border_margin
        text_x = border_margin + 15

        for line_idx, line in enumerate(wrapped_lines):
            if line_idx == 0:
                c.drawString(number_x, current_y, f"{idx}.")
            c.drawString(text_x, current_y, line)
            current_y -= line_height

        current_y -= 4

    return current_y - padding_bottom