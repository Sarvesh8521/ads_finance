import os
from reportlab.pdfgen import canvas
from reportlab.lib.pagesizes import A4
from sqlalchemy.orm import joinedload
from generate_pdf.common.text_lines import wrap_text_lines
from generate_pdf.common.header import draw_header
from generate_pdf.common.footer import draw_footer
from generate_pdf.release_order.vendor_ro_info_box import draw_vendor_ro_info_box
from generate_pdf.release_order.campaign_info_box import draw_campaign_info_box
from generate_pdf.insertion_order.io_items_table import draw_io_items_table
from server.db import get_db
from apps.invoice.models import ReleaseOrder
from apps.user.models import User


def generate_insertion_order_pdf(release_order_id, test=False):
    db = next(get_db())
    release_order = db.query(ReleaseOrder).options(
        joinedload(ReleaseOrder.vendor),
        joinedload(ReleaseOrder.estimate),
    ).filter(ReleaseOrder.id == release_order_id).first()

    print("DEBUG: Insertion Order fetched =>", release_order)

    if release_order is None:
        print('Insertion Order not found')
        return "Insertion Order not found"

    if release_order.io_approval_status != "approved" \
       or not release_order.release_order_number_text:
        print("DEBUG: RO not available / RO not approved =>", release_order)
        return "RO not available / RO not approved"

    os.makedirs(release_order.pdf_path, exist_ok=True)
    pdf_filename = os.path.join(release_order.pdf_path, release_order.filename)

    c = canvas.Canvas("insertion_order.pdf" if test else pdf_filename, pagesize=A4)
    next_y = draw_header(c, "I N S E R T I O N    O R D E R")
    next_y = draw_vendor_ro_info_box(c, next_y, release_order,
                                     'insertion_order', release_order.insertion_order_number_text)
    next_y = draw_campaign_info_box(c, next_y, release_order)
    next_y = draw_io_items_table(c, next_y, release_order)
    draw_footer(c)

    c.save()

