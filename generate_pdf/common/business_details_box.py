from generate_pdf.common.page import width, height, border_margin


def draw_business_details_box(c, start_y, lines):
    space_above_line = 20
    space_below_line = 20
    line_gap = 10
    text_gap = 14
    padding_bottom = 10
    current_y = start_y - space_above_line  # spacing above line

    # ===== STEP 1: CHECK space for line + 1 text =====
    required_height = line_gap + space_below_line + 10

    if current_y - required_height < border_margin:
        c.showPage()
        c.setFont("Helvetica-Bold", 9)
        current_y = height - border_margin - 20

    # ===== DRAW HORIZONTAL LINE =====
    c.setLineWidth(1.5)
    c.line(border_margin, current_y, width - border_margin, current_y)

    current_y -= space_below_line

    # ===== DRAW TEXT =====
    c.setFont("Helvetica-Bold", 9)

    for line in lines:
        # check if this line fits
        if current_y - text_gap < border_margin:
            c.showPage()
            c.setFont("Helvetica-Bold", 9)

            # redraw line on new page
            current_y = height - border_margin - 20
            c.line(border_margin, current_y, width - border_margin, current_y)
            current_y -= space_below_line

        c.drawString(border_margin, current_y, line)
        current_y -= text_gap

    return current_y