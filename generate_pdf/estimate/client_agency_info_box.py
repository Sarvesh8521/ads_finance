from reportlab.pdfgen import canvas
from reportlab.lib.pagesizes import A4
from generate_pdf.common.text_lines import wrap_text_lines
from generate_pdf.common.page import width, height, border_margin


def draw_client_estimate_block(c, start_y):
    block_width = width - (2 * border_margin)
    padding = 8
    line_height = 12
    available_width = (block_width / 2) - (2 * padding)
    left_lines = [
        "Client’s Bill-To Address,",
        "Adhook Marketing",
        "01, Samrudhi Bunglow, Next To Siddhatek CHS, Pandurangm Anant Nagar, Phoolpada Road, Virar - 401305.",
        "Brand: Paid Media",
        "",
        "Client E-mail: amit@upstreetmarketing.com",
        "",
        "Client PAN: GHJKP4526T",
        "Client GSTIN: 27HHJOLP14523D1Z1",
        "Campaign Title: Paid Media Campaign",
        "Campaign Duration: 30 days",
    ]
    wrapped_left_lines = wrap_text_lines(
        c,
        left_lines,
        available_width,
        font_name="Helvetica-Bold",
        font_size=9
    )
    
    right_lines = [
        "Estimate No.: ADS/EST/2026/0001",
        "Estimate Date: 24-03-2026",
        "",
        "Agency Address:",
        "Auburn Digital Solutions Pvt. Ltd.,",
        "Unit No.: 22, 2nd Floor, Der Deutsche Parkz,",
        "Beside Nahur Railway Station, Nahur (West),",
        "Mumbai – 400 078, Maharashtra.",
        "Agency GSTIN: 27BBLKHS7895C7Z1",
        "Client PO Ref.: Rahul Kumar",
    ]

    wrapped_right_lines = wrap_text_lines(
        c,
        right_lines,
        available_width,
        font_name="Helvetica-Bold",
        font_size=9
    )

    max_lines = max(len(wrapped_left_lines), len(wrapped_right_lines))

    block_height = (max_lines * line_height) + (2 * padding)
    block_x = border_margin
    block_y = start_y - block_height - 10

    # ===== OUTER RECTANGLE =====
    c.rect(block_x, block_y, block_width, block_height)

    # ===== VERTICAL DIVIDER =====
    mid_x = block_x + (block_width / 2)
    c.line(mid_x, block_y, mid_x, block_y + block_height)

    # ===== TEXT SETTINGS =====

    left_x = block_x + padding
    right_x = mid_x + padding

    y_left = block_y + block_height - 15
    y_right = y_left

    c.setFont("Helvetica-Bold", 9)

    for line in wrapped_left_lines:
        c.drawString(left_x, y_left, line)
        y_left -= 12
    for line in wrapped_right_lines:
        c.drawString(right_x, y_right, line)
        y_right -= 12
    return block_y