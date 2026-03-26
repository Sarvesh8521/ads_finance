from generate_pdf.common.page import width, border_margin


def draw_footer(c):
    footer_y = border_margin + 15  # slightly above bottom

    c.setFont("Helvetica-Bold", 9)

    lines = [
        "Auburn Digital Solutions Pvt. Ltd.",
        "Unit No.: 22, 2nd Floor, Der Deutsche Parkz, Beside Nahur Railway Station, Nahur (West), "
        "Mumbai – 400 078, Maharashtra."
    ]

    for i, line in enumerate(lines):
        c.drawCentredString(width / 2, footer_y + (12 * (len(lines) - i - 1)), line)