import json
from os import makedirs
import os
from reportlab.lib.pagesizes import A4
from fastapi import HTTPException
from reportlab.pdfgen import canvas
from reportlab.lib.utils import ImageReader
from reportlab.platypus import Table, TableStyle
from reportlab.lib import colors
import textwrap
from sqlalchemy.orm import joinedload
from server.db import get_db
from apps.invoice.models import ReleaseOrder
from apps.user.models import User
from generate_estimate import (
    format_in_indian_style,
    get_pdf_table_data,
    merge_pdf_table_data,
    get_col_widths,
    create_table,
    draw_page_border,           
    draw_footer,                
    get_item_row_heights,      
    add_page_number             
)



def generate_insertion_order_pdf(release_order_id):
    db = next(get_db())
    release_order = db.query(ReleaseOrder).options(
        joinedload(ReleaseOrder.vendor),
        joinedload(ReleaseOrder.estimate),
    ).filter(ReleaseOrder.id == release_order_id).first()

    if not release_order:
        print("Release order not found")
        
        
    if release_order.io_approval_status != "approved" \
       or not release_order.insertion_order_number_text:
        raise HTTPException(
            status_code=400,
            detail="Cannot generate PDF until CS Head has approved and an IO number has been assigned"
        )

    agency = {
        'name_for_header': 'Auburn Digital Solutions Private Limited',
        'name_for_sign': 'Auburn Digital Solutions Pvt Ltd',
        'name_short': 'Auburn Digital Solutions',
        'address_one_line': 'Unit No 22, 2nd Floor, Der Deutsche Parkz, '
                            'Subhash Nagar Road Bhandup West, Mumbai - 400078.',
        'website': 'www.auburnsolutions.com',
        'email': 'accounts@auburnsolutions.com',
        'logo_path': 'pdf/files/Agency/Auburn/auburn_logo.jpg',
        'stamp_path': 'pdf/files/Agency/Auburn/auburn_stamp.jpg',
        'gstin': '27AALCA5168M1Z3',
        'contact_one_line': 'Contact: +91 98204 22222'      
    }

    table_data = [["Site Name", "Ad Unit", "Buying Type", "Media Cost", "Total Cost (GST inc.)"]]
    subtotal = 0

    def wrap_text(text, width=12):
        return "\n".join(textwrap.wrap(str(text), width))


    pdf_filepath = release_order.pdf_path
    makedirs(pdf_filepath, exist_ok=True)
    pdf_filename = os.path.join(pdf_filepath, release_order.filename)
    
    c = canvas.Canvas(pdf_filename, pagesize=A4)
    width, height = A4
    border_margin = 20  

    
    draw_page_border(c, width, height, border_margin)
    draw_footer(c, width, border_margin, agency)
 
    logo = ImageReader(agency['logo_path'])
    logo_width, logo_height = 105, 53
    logo_x, logo_y = border_margin, height - border_margin - logo_height 
    c.drawImage(logo, logo_x, logo_y, width=logo_width, height=logo_height, mask='auto')    

    c.setFont("Helvetica-Bold", 22)
    heading_text = agency["name_for_header"]
    heading_x = (width / 2) - (c.stringWidth(heading_text, "Helvetica-Bold", 22) / 2) + 50
    c.drawString(heading_x, logo_y + 5, heading_text)


    line_y = logo_y - 20  
    c.setLineWidth(1)
    c.line(border_margin, line_y, width - border_margin, line_y)


    release_order_y = line_y - 15
    c.setFont("Helvetica-Bold", 12)
    c.drawString((width / 2) - (c.stringWidth("INSERTION ORDER", "Helvetica-Bold", 12) / 2),
                release_order_y, "INSERTION ORDER")


    underline_y = release_order_y - 2
    underline_width = c.stringWidth("INSERTION ORDER", "Helvetica-Bold", 12)
    c.line((width / 2) - (underline_width / 2), underline_y, (width / 2) + (underline_width / 2), underline_y)

    details_y = underline_y - 20
    left_margin = border_margin + 5
    right_margin = width - border_margin - 140

  
    c.setFont("Helvetica-Bold", 10)
    c.drawString(left_margin, details_y, "IO Number")
    release_order_number_text = release_order.insertion_order_number_text
    c.drawString(left_margin + 110, details_y, f":   {release_order_number_text}")
    c.drawString(right_margin + 20, details_y, "Date")
    c.drawString(right_margin + 60, details_y,
                 f':   {release_order.creation_date.strftime("%d-%m-%Y")}')

    details_y -= 15
    c.setFont("Helvetica", 10)
    c.drawString(left_margin, details_y, "Publisher Name")
    c.drawString(left_margin + 110, details_y, 	f":   {release_order.vendor.name}")

    if release_order.vendor.address:
        details_y -= 15
        c.drawString(left_margin, details_y, "Publisher Address")
        publisher_addresss = release_order.vendor.address.splitlines()
        c.drawString(left_margin + 110, details_y, f":   {publisher_addresss[0]}")
        details_y -= 12
        for line in publisher_addresss[1:]:
            c.drawString(left_margin + 121, details_y, line)
            details_y -= 12
    else:
        pass
        # details_y -= 15;details_y -= 12;details_y -= 12


    if release_order.vendor.gstin:
        details_y -= 15
        c.drawString(left_margin, details_y, "Publisher GSTIN")
        c.drawString(left_margin + 110, details_y, f":   {release_order.vendor.gstin}")
    else:
        pass
        # details_y -= 15


    details_y -= 15
    c.drawString(left_margin, details_y, "Campaign Name")
    c.drawString(left_margin + 110, details_y, f":   {release_order.estimate.campaign_name}")

    details_y -= 15
    c.setFont("Helvetica-Bold", 10)
    c.drawString(right_margin - 50, details_y, "Campaign Start Date")
    c.drawString(right_margin + 60, details_y,
                 f':   {release_order.estimate.campaign_start_date.strftime("%d-%m-%Y")}')

    details_y -= 15
    c.drawString(right_margin - 50, details_y, "Campaign End Date")
    c.drawString(right_margin + 60, details_y,
                 f':   {release_order.estimate.campaign_end_date.strftime("%d-%m-%Y")}')

    details_y -= 15
    c.setFont("Helvetica", 10)
    c.drawString(left_margin, details_y, "CS Name")

    created_by = db.query(User).filter(User.id == release_order.created_by).first()          
    c.drawString(left_margin + 110, details_y, f':   {created_by.name}')

    details_y -= 15
    c.drawString(left_margin, details_y, "Approved By")

    team_lead_name = "N/A"
    if hasattr(release_order, "team_lead") and release_order.team_lead:
        team_lead_obj = db.query(User).filter(User.id == release_order.team_lead).first()
        if team_lead_obj:
            team_lead_name = team_lead_obj.name

    c.drawString(left_margin + 110, details_y, f':   {team_lead_name}')

    FOOTER_HEIGHT = 40
    available_space = details_y - border_margin - FOOTER_HEIGHT - 20 
    items = json.loads(release_order.insertion_items)

    # Construct item rows
    item_rows = []
    for item in items:
        media_cost = float(item["media_cost"])
        media_cost_gst_amount = media_cost + (media_cost * 0.18)
        item_rows.append([
            item["site_name"],
            item["ad_unit"],
            item["buying_type"],
            f"{media_cost:.2f}",
            f"{media_cost_gst_amount:.2f}"
        ])

    # Define column widths and alignments
    col_widths = get_col_widths(width, border_margin, [0.25, 0.20, 0.15, 0.20, 0.20])

    header_data = get_pdf_table_data(
        [["Site Name", "Ad Unit", "Buying Type", "Media Cost", "Total Cost (GST inc.)"]],
        ["center"] * 5,
        [True]
    )

    body_data = get_pdf_table_data(
        item_rows,
        ["left", "left", "center", "right", "right"],
        [False] * len(item_rows)
    )

    table_data_all = header_data + body_data

    # Measure row heights
    row_heights = get_item_row_heights(table_data_all, col_widths)

    fitting_rows = []
    fitting_borders = []
    used_height = 0

    for i, row in enumerate(table_data_all):
        row_height = row_heights[i]
        if used_height + row_height > available_space:
            break
        fitting_rows.append(row)
        fitting_borders.append([1, 1, 1, 1, 1])
        used_height += row_height

    remaining_rows = table_data_all[len(fitting_rows):]
    remaining_borders = [[1, 1, 1, 1, 1]] * len(remaining_rows)

    # Draw table
    if not remaining_rows:
        full_table = create_table(fitting_rows, col_widths, fitting_borders)
        table_y = details_y - used_height - 20
        full_table.wrapOn(c, width, height)
        full_table.drawOn(c, border_margin, table_y)
        terms_y = table_y - 20
    else:
        table_page1 = create_table(fitting_rows, col_widths, fitting_borders)
        table_y = details_y - used_height - 20
        table_page1.wrapOn(c, width, height)
        table_page1.drawOn(c, border_margin, table_y)

        add_page_number(c, c.getPageNumber(), None, width, border_margin)
        c.showPage()
        draw_page_border(c, width, height, border_margin)
        draw_footer(c, width, border_margin, agency)

        table_page2 = create_table(remaining_rows, col_widths, remaining_borders, apply_header_style=False)
        table_page2.wrapOn(c, width, height)
        table2_y = height - table_page2._height - border_margin - 40
        table_page2.drawOn(c, border_margin, table2_y)
        terms_y = table2_y - 20
 

    c.setFont("Helvetica-Bold", 10)
    c.drawString(border_margin + 10, terms_y, "The Publisher shall agree to the following:")
    terms_y -= 15
    c.setFont("Helvetica", 9)

    terms = [
        "1. In case of any shortfall in the Deliverables at the end of the said period in the Release Order (IO), pro rata payments will be made.",
        "2. The Publisher agrees not to resell any creatives to other 3rd parties. Only approved creatives, subject lines, and other details to be used by publisher.",
        f"3. For any changes in the deliverables of the IO, the publisher will intimate {agency['name_for_sign']} in writing within 24 hours of receipt of IO.",
        "4. In case of non-availability of inventory the portal will have to get back in 24 hours.",
        "5. The Publisher agrees to include a copy of the IO along with the invoice.",
        "6. The Publisher represents and warrants that all content, products, and services on its website are legal to distribute and that it owns or has the legal right to use any and all copyrighted material.",
        f"7. Publisher will hold the IO as confidential and will not disclose the terms of the agreement to any other person/party without {agency['name_short']}'s consent.",
        "8. In case of the campaign being stopped before the end date due to any unforeseen circumstances, the payment shall be made on a pro rata basis of days or deliverables till the campaign was active.",
        "9. Lead valid terms are decided, valid lead count will be shared every alternate day.",
        "10. Final count will be shared by the 10th of the next month for the previous month.",
        "11. Invoice shall be sent to accounts@auburnsolutions.com within 15 days of delivering the Campaign.",
        "12. Hardcopy of the invoice shall be delivered at the below-mentioned address.",
        "13. Payment 60 days.",
        f"14. GSTIN: {agency['gstin']}."
    ]

    for line in terms:
        wrapped_lines = textwrap.wrap(line, width=110)
        for wrapped in wrapped_lines:
            if terms_y < border_margin + FOOTER_HEIGHT + 20:
                add_page_number(c, c.getPageNumber(), None, width, border_margin)
                c.showPage()
                draw_page_border(c, width, height, border_margin)
                draw_footer(c, width, border_margin, agency)
                terms_y = height - border_margin - FOOTER_HEIGHT - 10

                c.setFont("Helvetica-Bold", 10)
                c.drawString(border_margin + 10, terms_y, "The Publisher shall agree to the following:")
                terms_y -= 15
                c.setFont("Helvetica", 9)

            c.drawString(border_margin + 10, terms_y, wrapped)
            terms_y -= 12
    
    # Final signature block
    signature_stamp = ImageReader(agency["stamp_path"])
    stamp_width = 100
    stamp_height = 50
    stamp_x = width - border_margin - stamp_width - 10

    final_info_top = [
        "Credit Period : 60 Days",
        "SAC Code : 998361",
        f"GST No. : {release_order.vendor.gstin or 'N/A'}",
        f"Publisher Signature and Stamp"
    ]

    final_info_bottom = [
        "Agency Contact",
        f"( For {agency['name_for_sign']} )",
        release_order.vendor.name,
        agency['address_one_line'],
        f"{agency['website']} | {agency['email']}"
    ]

    # If not enough space left, add new page
    if terms_y < border_margin + FOOTER_HEIGHT + 140:
        add_page_number(c, c.getPageNumber(), None, width, border_margin)
        c.showPage()
        draw_page_border(c, width, height, border_margin)
        draw_footer(c, width, border_margin, agency)
        terms_y = height - border_margin - FOOTER_HEIGHT - 10

    c.setFont("Helvetica-Bold", 10)
    for line in final_info_top:
        c.drawString(border_margin + 10, terms_y, line)
        terms_y -= 15

    terms_y -= 10
    c.drawImage(signature_stamp, stamp_x, terms_y - stamp_height, width=stamp_width, height=stamp_height, mask='auto')
    terms_y -= stamp_height + 15

    c.setFont("Helvetica-Bold", 10)
    c.drawString(border_margin + 10, terms_y, final_info_bottom[2])  # Vendor Name

    terms_y -= 20
    c.setFont("Helvetica", 8)
    c.drawString(border_margin + 10, terms_y, final_info_bottom[3])  # Address
    c.drawString(border_margin + 10, terms_y - 12, final_info_bottom[4])  # Website + Email
    
    c.save()
    print(f"PDF saved as {pdf_filename}")

if __name__ == "__main__":
    generate_insertion_order_pdf(1)

