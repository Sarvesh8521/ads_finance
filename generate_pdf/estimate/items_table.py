from num2words import num2words
from generate_pdf.common.page import width, border_margin


def draw_estimate_table(c, start_y):
    table_x = border_margin
    table_width = width - (2 * border_margin)

    row_height = 18

    # Column widths
    col1_w = table_width * 0.75
    col2_w = table_width * 0.25

    col1_x = table_x
    col2_x = table_x + col1_w

    y = start_y - 20  # spacing from previous block

    def draw_row(text_left="", text_right="", bold=False):
        nonlocal y

        c.setFont("Helvetica-Bold" if bold else "Helvetica-Bold", 9)

        # Draw cells
        c.rect(col1_x, y - row_height, col1_w, row_height)
        c.rect(col2_x, y - row_height, col2_w, row_height)

        # Left text
        c.drawString(col1_x + 5, y - 12, text_left)

        # Right text (right aligned)
        if text_right:
            c.drawRightString(col2_x + col2_w - 5, y - 12, text_right)

        y -= row_height

    # ===== HEADER =====
    draw_row("Particulars/ Description", "Amount (NET)", bold=True)

    # ===== ITEMS =====
    draw_row("Google Ads Campaign", "40,000", bold=True)
    draw_row("Meta Ads Campaign", "50,000", bold=True)

    # ===== AGENCY FEE =====
    draw_row("Agency Fee @ 4%", "3,600")

    # ===== SUMMARY =====
    draw_row("Sub-Total before tax", "93,600")
    draw_row("CGST @ 9%", "8,424")
    draw_row("SGST @ 9%", "8,424")
    draw_row("GRAND TOTAL", "1,10,448", bold=True)

    # ===== MERGED ROW: TOTAL IN WORDS =====
    c.rect(col1_x, y - row_height, table_width, row_height)
    c.drawString(col1_x + 5, y - 12, f"Total Amount (in words) {num2words(110448, lang='en_IN')}")
    y -= row_height

    # ===== MERGED ROW: PAYMENT TERMS =====
    c.rect(col1_x, y - row_height, table_width, row_height)
    c.drawString(col1_x + 5, y - 12, "Payment terms: 30 days net")
    y -= row_height

    return y