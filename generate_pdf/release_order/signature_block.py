from reportlab.lib.utils import ImageReader
from generate_pdf.common.page import border_margin, height


def draw_signature_block(c, start_y, release_order):
    if release_order.finance_approval_status == 'approved':
        issue_date = release_order.finance_approval_date.strftime("%d/%m/%Y")
    else:
        return start_y
    current_y = start_y
    if current_y - 118 < border_margin:
        c.showPage()
        current_y = height - border_margin - 20
    block_start_y = current_y
    line_gap = 10
    padding_bottom = 10
    text = "For Auburn Digital Solutions Pvt. Ltd."
    c.setFont("Helvetica-Bold", 9)
    c.drawString(border_margin, current_y, text)
    current_y -= line_gap

    signature_stamp = ImageReader('pdf/files/Agency/Auburn/auburn_stamp.jpg')
    stamp_width = 100
    stamp_height = 50
    c.drawImage(signature_stamp, border_margin, current_y - stamp_height - 5,
                width=stamp_width, height=stamp_height, mask='auto')
    current_y -= stamp_height*1.8 - line_gap
    c.drawString(border_margin, current_y, "Signatory")
    current_y -= line_gap + 4
    c.drawString(border_margin, current_y, "Name: Kishore Babu Pendyala")
    current_y -= line_gap + 4
    c.drawString(border_margin, current_y, f"Date: {issue_date}")
    block_end_y = current_y
    print(block_start_y - block_end_y)
    return current_y - padding_bottom