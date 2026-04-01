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
from generate_pdf.release_order.terms_and_condition_box import draw_ro_tnc
from server.db import get_db
from apps.invoice.models import ReleaseOrder
from apps.user.models import User


def generate_insertion_order_pdf(insertion_order_id, test=False):
    type = "insertion_order"
    approval_status = 'pending'
    db = next(get_db())
    insertion_order = db.query(ReleaseOrder).options(
        joinedload(ReleaseOrder.vendor),
        joinedload(ReleaseOrder.estimate),
    ).filter(ReleaseOrder.id == insertion_order_id).first()

    if insertion_order is None:
        print('Insertion Order not found')
        return "Insertion Order not found"
    print("DEBUG: Insertion Order fetched")

    if insertion_order.io_approval_status != "approved":
        return "IO not approved"
    print("DEBUG: Insertion Order is Approved")
    os.makedirs(insertion_order.io_pdf_path, exist_ok=True)
    pdf_filename = os.path.join(insertion_order.io_pdf_path, insertion_order.io_filename)
    approval_by = db.query(User.name).filter(User.id == insertion_order.io_approval_by_id).first()
    c = canvas.Canvas("insertion_order.pdf" if test else pdf_filename, pagesize=A4)
    next_y = draw_header(c, "I N S E R T I O N    O R D E R")
    next_y = draw_vendor_ro_info_box(c, next_y, insertion_order, type, approval_status, approval_by=approval_by)
    next_y = draw_campaign_info_box(c, next_y, insertion_order)
    next_y = draw_io_items_table(c, next_y, insertion_order)
    next_y = draw_ro_tnc(c, next_y)
    # draw_footer(c)
    c.save()
    print("DEBUG: Insertion Order PDF Generated")
    return 'Done'

