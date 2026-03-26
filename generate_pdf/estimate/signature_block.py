from generate_pdf.common.page import width, height, border_margin


def draw_signature_block(c, start_y, estimate):
    block_height = 150
    padding = 10
    line_gap = 12

    block_width = width - (2 * border_margin)

    # ===== CHECK FIT =====
    if start_y - block_height < (border_margin+50):
        c.showPage()
        c.setFont("Helvetica-Bold", 9)
        start_y = height - border_margin - 20

    block_x = border_margin
    block_y = start_y - block_height

    # ===== OUTER RECTANGLE =====
    c.rect(block_x, block_y, block_width, block_height)

    # ===== VERTICAL DIVIDER =====
    mid_x = block_x + (block_width / 2)
    c.line(mid_x, block_y, mid_x, block_y + block_height)

    # ===== TEXT START =====
    left_x = block_x + padding
    right_x = mid_x + padding

    y_left = block_y + block_height - padding
    y_right = y_left

    # ===== LEFT SIDE =====
    c.setFont("Helvetica-Bold", 9)
    c.drawString(left_x, y_left, "For Auburn Digital Solutions Pvt. Ltd.")
    y_left -= 99

    c.setFont("Helvetica-Bold", 9)
    c.drawString(left_x, y_left, "Signatory")
    y_left -= line_gap * 2

    c.drawString(left_x, y_left, "Name:")
    y_left -= line_gap

    c.drawString(left_x, y_left, "Date:")

    # ===== RIGHT SIDE =====
    c.setFont("Helvetica-Bold", 9)
    c.drawString(right_x, y_right, "We accept the above estimate and hereby give you the")
    y_right -= line_gap
    c.drawString(right_x, y_right, "go-ahead.")
    y_right -= line_gap

    c.drawString(right_x, y_right, f"For {estimate.advertiser.name}")
    prefix_width = c.stringWidth("For", "Helvetica-Bold", 9)
    name_width = c.stringWidth(estimate.advertiser.name, "Helvetica-Bold", 9)

    # Start & end of underline
    line_start_x = right_x + prefix_width
    line_end_x = line_start_x + name_width + 5

    # Draw underline (slightly below text)
    c.setLineWidth(0.5)
    c.line(line_start_x, y_right - 2, line_end_x, y_right - 2)

    y_right -= 75

    c.setFont("Helvetica-Bold", 9)
    c.drawString(right_x, y_right, "Signatory")
    y_right -= line_gap * 2

    c.drawString(right_x, y_right, "Name:")
    y_right -= line_gap

    c.drawString(right_x, y_right, "Date:")

    return block_y - 15  # spacing after block