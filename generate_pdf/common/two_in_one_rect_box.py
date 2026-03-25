from generate_pdf.common.text_lines import wrap_text_lines
from generate_pdf.common.page import width, height, border_margin


def draw_two_in_one_rect_box(c, start_y, left_lines, right_lines):
    c.setFont("Helvetica-Bold", 9)
    padding = 8
    line_height = 12
    current_y = start_y - 15

    block_width = width - (2 * border_margin)
    available_width = (block_width / 2) - (2 * padding)
    wrapped_left = wrap_text_lines(c, left_lines, available_width)
    wrapped_right = wrap_text_lines(c, right_lines, available_width)

    left_index = 0
    right_index = 0
    while left_index < len(wrapped_left) or right_index < len(wrapped_right):
        # ===== AVAILABLE HEIGHT ON PAGE =====
        available_height = current_y - border_margin
        max_lines_per_page = int((available_height - padding) / line_height)

        # ===== SLICE DATA =====
        left_chunk = wrapped_left[left_index:left_index + max_lines_per_page]
        right_chunk = wrapped_right[right_index:right_index + max_lines_per_page]

        lines_in_this_page = max(len(left_chunk), len(right_chunk))

        block_height = (lines_in_this_page * line_height) + (2 * padding)

        block_x = border_margin
        block_y = current_y - block_height

        # ===== DRAW RECTANGLE =====
        c.rect(block_x, block_y, block_width, block_height)

        mid_x = block_x + (block_width / 2)
        c.line(mid_x, block_y, mid_x, block_y + block_height)

        # ===== TEXT POSITIONS =====
        left_x = block_x + padding
        right_x = mid_x + padding

        y_left = block_y + block_height - padding - 6
        y_right = y_left

        # ===== DRAW LEFT =====
        for line in left_chunk:
            if line:
                c.drawString(left_x, y_left, line)
            y_left -= line_height

        # ===== DRAW RIGHT =====
        for line in right_chunk:
            if line:
                c.drawString(right_x, y_right, line)
            y_right -= line_height

        # ===== MOVE INDEX =====
        left_index += len(left_chunk)
        right_index += len(right_chunk)

        # ===== NEXT PAGE =====
        if left_index < len(wrapped_left) or right_index < len(wrapped_right):
            c.showPage()
            c.setFont("Helvetica-Bold", 9)
            current_y = height - border_margin - 10
        else:
            current_y = block_y - 10  # spacing after block

    return current_y