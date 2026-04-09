import os
from reportlab.pdfgen import canvas
from reportlab.lib.pagesizes import A4
from sqlalchemy.orm import joinedload
from generate_pdf.common.text_lines import wrap_text_lines
from generate_pdf.common.header import draw_header
from generate_pdf.common.footer import draw_footer
from generate_pdf.release_order.vendor_ro_info_box import draw_vendor_ro_info_box
from generate_pdf.release_order.campaign_info_box import draw_campaign_info_box
from generate_pdf.release_order.ro_items_table import draw_ro_items_table
from generate_pdf.release_order.business_details_box import draw_ro_business_details_box
from generate_pdf.release_order.terms_and_condition_box import draw_ro_tnc
from generate_pdf.release_order.signature_block import draw_signature_block
from server.db import get_db
from apps.invoice.models import ReleaseOrder
from apps.user.models import User


def generate_release_order_pdf(release_order_id, approval_status, test=False):
    db = next(get_db())
    release_order = db.query(ReleaseOrder).options(
        joinedload(ReleaseOrder.vendor),
        joinedload(ReleaseOrder.estimate),
    ).filter(ReleaseOrder.id == release_order_id).first()

    if release_order is None:
        return "Release Order not found"
    print("DEBUG: Release Order fetched =>", release_order)

    if not release_order.team_approved_by_id:
        print("Release Order not approved by team")
        return "Release Order not approved by team"

    if release_order.finance_approval_status != "approved" and approval_status=='approved':
        print("RO not approved")
        return "RO not available / RO not approved"
    print("DEBUG: Release Order is Approved")
    print(release_order.ro_pdf_path)
    pdf_filename = None
    if not test:
        os.makedirs(release_order.ro_pdf_path, exist_ok=True)
        pdf_filename = os.path.join(release_order.ro_pdf_path, release_order.ro_filename)
    approval_by = None
    if approval_status == 'pending':
        approval_by = db.query(User.name).filter(User.id == release_order.team_approved_by_id).first()
    canvas_filename = ("release_order.pdf" if test else pdf_filename)
    c = canvas.Canvas(canvas_filename, pagesize=A4)
    next_y = draw_header(c,
                         ("P U R C H A S E    O R D E R"
                          if approval_status == 'approved' else
                          "P E N D I N G    P U R C H A S E    O R D E R"))
    next_y = draw_vendor_ro_info_box(c, next_y, release_order, 'release_order', approval_status,
                                     approval_by=approval_by)
    next_y = draw_campaign_info_box(c, next_y, release_order)
    next_y = draw_ro_items_table(c, next_y, release_order)
    next_y = draw_ro_business_details_box(c, next_y)
    next_y = draw_ro_tnc(c, next_y)
    next_y = draw_signature_block(c, next_y, release_order)
    # draw_footer(c)
    c.save()
    print("DEBUG: Release Order PDF Generated")
    return 'Done'

