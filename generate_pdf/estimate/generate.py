from reportlab.pdfgen import canvas
from reportlab.lib.pagesizes import A4
from generate_pdf.common.text_lines import wrap_text_lines
from generate_pdf.estimate.client_agency_info_box import draw_client_estimate_block
from generate_pdf.common.header import draw_header
from generate_pdf.estimate.items_table import draw_estimate_table


def generate_pdf():
    c = canvas.Canvas("estimate.pdf", pagesize=A4)
    next_y = draw_header(c, "E  S  T  I  M  A  T  E")
    next_y = draw_client_estimate_block(c, next_y)
    next_y = draw_estimate_table(c, next_y)

    c.save()

