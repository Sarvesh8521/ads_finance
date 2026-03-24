from reportlab.lib.utils import ImageReader
from generate_pdf.common.page import width, height, border_margin


def draw_header(c, order_name):
    # ===== LOGO =====
    logo_path = "pdf/files/Agency/Auburn/auburn_logo.jpg"

    logo_width = 120
    logo_height = 50

    logo_x = border_margin
    logo_y = height - border_margin - logo_height

    logo = ImageReader(logo_path)
    c.drawImage(logo, logo_x, logo_y,
                width=logo_width,
                height=logo_height,
                mask='auto')

    # ===== ESTIMATE BOX =====
    box_width = width - (2 * border_margin)
    box_height = 25

    box_x = border_margin
    box_y = logo_y - 35   # spacing below logo

    # Draw rectangle
    c.rect(box_x, box_y, box_width, box_height)

    # ===== TEXT: E S T I M A T E =====
    c.setFont("Helvetica-Bold", 12)

    text = order_name

    text_width = c.stringWidth(text, "Helvetica-Bold", 12)

    text_x = box_x + (box_width / 2) - (text_width / 2)
    text_y = box_y + (box_height / 2) - 4

    c.drawString(text_x, text_y, text)

    return box_y  # return Y for next content