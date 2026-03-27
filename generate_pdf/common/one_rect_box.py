from generate_pdf.common.page import width, height, border_margin
from generate_pdf.common.text_lines import wrap_text_lines


def draw_single_rect_block(c, start_y, wrapped_lines):
    space_above_box = 0
    padding = 8
    line_height = 12
    spacing_after = 10
    block_width = width - (2 * border_margin)

    c.setFont("Helvetica-Bold", 9)
    index = 0
    current_y = start_y + space_above_box# spacing above block

    while index < len(wrapped_lines):

        # ===== AVAILABLE HEIGHT =====
        available_height = current_y - border_margin

        max_lines = int((available_height - padding) / line_height)

        # ensure at least 1 line fits
        if max_lines <= 0:
            c.showPage()
            c.setFont("Helvetica-Bold", 9)
            current_y = height - border_margin - 20
            continue

        chunk = wrapped_lines[index:index + max_lines]
        lines_count = len(chunk)

        block_height = (lines_count * line_height) + (2 * padding)

        block_x = border_margin
        block_y = current_y - block_height

        # ===== DRAW RECTANGLE =====
        c.rect(block_x, block_y, block_width, block_height)

        # ===== DRAW TEXT =====
        text_x = block_x + padding
        text_y = block_y + block_height - padding - 6

        for line in chunk:
            c.drawString(text_x, text_y, line)
            text_y -= line_height

        # ===== MOVE POINTER =====
        index += lines_count

        # ===== NEXT PAGE =====
        if index < len(wrapped_lines):
            c.showPage()
            c.setFont("Helvetica-Bold", 9)
            current_y = height - border_margin - 20
        else:
            current_y = block_y - spacing_after

    return current_y