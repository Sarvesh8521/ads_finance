from reportlab.platypus import Paragraph
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from generate_pdf.common.page import width, height, border_margin
from generate_pdf.common.text_lines import wrap_text_lines
from .tnc import terms_and_conditions
styles = getSampleStyleSheet()


def draw_ro_tnc(c, start_y):
    tnc_block_start = start_y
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

    tnc_title_style = ParagraphStyle(
        "TitleUnderline",
        parent=styles["Normal"],
        fontName="Helvetica-Bold",
        fontSize=10,
        leading=12,
    )

    # ===== TITLE =====
    text = '<u>Purchase Order Terms and Conditions</u>'
    p = Paragraph(text, tnc_title_style)
    w, h = p.wrap(width - (2 * border_margin), 100)
    p.drawOn(c, border_margin, current_y - h)
    current_y -= h

    body_style = ParagraphStyle(
        "BodyText",
        parent=styles["Normal"],
        fontName="Helvetica",
        fontSize=9,
        leading=12,
    )

    # ===== BODY TEXT =====
    body_text = ("The below terms include the Purchase Order incorporating between "
                 "Auburn Digital Solutions Pvt. Ltd. (“Agency/We/Our/Us”) and Supplier (“You”) "
                 "identified in the PO.)")

    p_body = Paragraph(body_text, body_style)

    w, h = p_body.wrap(max_width, 100)

    # ===== PAGE BREAK CHECK (important) =====
    if current_y - h < border_margin:
        c.showPage()
        c.setFont("Helvetica", 9)
        current_y = height - border_margin - 20
    current_y -= line_height
    p_body.drawOn(c, border_margin, current_y - h)
    current_y = current_y - h
    current_y -= line_height

    for tnc_number, tnc_text in enumerate(terms_and_conditions):
        tnc_number_text = f"{tnc_number+1}) "
        p_tnc_text = Paragraph(tnc_text, body_style)

        w_tnc_number_text = c.stringWidth(tnc_number_text, "Helvetica", 9)
        w_tnc_text, h_tnc_text = p_tnc_text.wrap(max_width - w_tnc_number_text - 9, 100)

        # ===== PAGE BREAK CHECK (important) =====
        if current_y - h_tnc_text < border_margin:
            c.showPage()
            c.setFont("Helvetica", 9)
            current_y = height - border_margin - 20

        current_y = current_y - line_gap + 4
        c.setFont("Helvetica", 9)
        c.drawString(border_margin + border_margin/2, current_y, tnc_number_text)
        p_tnc_text.drawOn(
            c,
            w_tnc_number_text + border_margin+border_margin/2,
            current_y - h_tnc_text + 9)
        current_y -= h_tnc_text

    return current_y - padding_bottom