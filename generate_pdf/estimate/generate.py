import os
from reportlab.pdfgen import canvas
from reportlab.lib.pagesizes import A4
from sqlalchemy.orm import joinedload
from generate_pdf.common.text_lines import wrap_text_lines
from generate_pdf.estimate.client_agency_info_box import draw_client_estimate_block
from generate_pdf.estimate.business_details_box import draw_estimate_business_details_box
from generate_pdf.estimate.terms_and_conditions_box import draw_estimate_tnc
from generate_pdf.common.header import draw_header
from generate_pdf.estimate.items_table import draw_estimate_table
from generate_pdf.estimate.signature_block import draw_signature_block
from generate_pdf.common.footer import draw_footer
from server.settings import PDF_DIRECTORY
from server.db import get_db
from apps.invoice.models import Estimate
from apps.user.models import User


def generate_estimate_pdf(estimate_id, test=False):
    db = next(get_db())
    estimate = db.query(Estimate).options(
        joinedload(Estimate.advertiser),
        joinedload(Estimate.estimate_items)).filter(Estimate.id == estimate_id).first()

    os.makedirs(estimate.pdf_path, exist_ok=True)
    pdf_filename = os.path.join(estimate.pdf_path, estimate.filename)
    if estimate is None:
        print("DEBUG: Estimate not found")
        return "Estimate not found"
    print("DEBUG: Estimate fetched")
    created_by = db.query(User.name).filter(User.id == estimate.created_by_id).first()
    c = canvas.Canvas("estimate.pdf" if test else pdf_filename, pagesize=A4)
    next_y = draw_header(c, "E  S  T  I  M  A  T  E")
    next_y = draw_client_estimate_block(c, next_y, estimate, created_by)
    next_y = draw_estimate_table(c, next_y, estimate)
    next_y = draw_estimate_business_details_box(c, next_y)
    next_y = draw_estimate_tnc(c, next_y)
    next_y = draw_signature_block(c, next_y, estimate)
    draw_footer(c)

    c.save()

