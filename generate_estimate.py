import os
import re
from reportlab.platypus import Paragraph, Table
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.platypus import Table, TableStyle
from reportlab.lib.utils import ImageReader
from reportlab.lib import colors
from reportlab.lib.pagesizes import A4
from reportlab.pdfgen.canvas import Canvas
from sqlalchemy.orm import joinedload
import textwrap
from datetime import date
from server.settings import PDF_DIRECTORY
from server.db import get_db
from apps.invoice.models import Estimate
from reportlab.pdfgen import canvas


page_states = []

def add_page_number(c, page_num, total_pages, width, border_margin):
    c.setFont("Helvetica", 8)
    if total_pages:
        page_text = f"Page {page_num} of {total_pages}"
    else:
        page_text = f"Page {page_num}"
    c.drawRightString(width - border_margin, border_margin - 10, page_text)




def draw_page_border(c, width, height, border_margin):
    c.setLineWidth(1)
    c.rect(border_margin, border_margin, width - 2 * border_margin, height - 2 * border_margin)

def get_item_row_heights(table_data, col_widths):
    dummy_canvas = Canvas("dummy.pdf")
    row_heights = []
    for row in table_data:
        tbl = Table([row], colWidths=col_widths)
        tbl.wrapOn(dummy_canvas, 0, 0)
        row_heights.append(tbl._rowHeights[0])
    return row_heights

def draw_footer(c, width, border_margin, agency):
    footer_y = border_margin + 20
    c.setFont("Helvetica", 8)
    
    # Footer content
    c.drawCentredString(width / 2, footer_y + 12, f"{agency['website']} | {agency['contact_one_line']}")
    c.drawCentredString(width / 2, footer_y, agency['address_one_line'])

    # Line above footer
    c.setLineWidth(1)
    c.line(border_margin, footer_y + 24, width - border_margin, footer_y + 24)



def format_in_indian_style(amount):
    amount = str(amount).replace(",", "")
    s = f"{float(amount):,.2f}"
    x, y = s.split(".")
    x = re.sub(r"(\d+)(?=(\d\d)+\d$)", r"\1,", x)
    return f"{x}.{y}"


def get_pdf_table_data(body, horizontal_alignments, bold):
    styles = getSampleStyleSheet()
    table_text_style = ParagraphStyle(
        "TableText",
        parent=styles["Normal"],
        fontSize=8,
        leading=10,
        wordWrap='LTR',
    )

    table_data = []
    for row_idx, row in enumerate(body):
        row_data = []
        for col_idx, cell in enumerate(row):
            cell_value = str(cell)
            align = horizontal_alignments[col_idx]
            is_bold = bold[row_idx] if row_idx < len(bold) else False
            para_text = f'<para alignment="{align}"><b>{cell_value}</b></para>' if is_bold else f'<para alignment="{align}">{cell_value}</para>'
            row_data.append(Paragraph(para_text, table_text_style))
        table_data.append(row_data)

    return table_data


def merge_pdf_table_data(tables):
    merged = []
    for tbl in tables:
        merged.extend(tbl)
    return merged


def get_col_widths(width, border_margin, percentages):
    inner_width = width - 2 * border_margin
    return [inner_width * pct for pct in percentages]


def create_table(table_data, col_widths, border_data, apply_header_style=True):

    table = Table(table_data, colWidths=col_widths, repeatRows=1)

    style_commands = [
        ("BOX", (0, 0), (-1, -1), 1, colors.black),
        ("GRID", (0, 0), (-1, -1), 1, colors.black),
        ("VALIGN", (0, 0), (-1, -1), "MIDDLE"),
        ("ALIGN", (0, 0), (-1, -1), "CENTER"),
    ]

    if apply_header_style:
        style_commands.extend([
            ("FONTNAME", (0, 0), (-1, 0), "Helvetica-Bold"),
            ("BACKGROUND", (0, 0), (-1, 0), colors.lightgrey),
        ])


    #Handle optional column merging
    for row_idx, structure in enumerate(border_data):
        col_start = 0
        for span in structure:
            if span == 2:
                style_commands.append(("SPAN", (col_start, row_idx), (col_start + 1, row_idx)))
            col_start += span

    #Total block
    num_total_rows = sum(1 for row in border_data if row == [2, 1])
    if num_total_rows > 0:
        style_commands.extend([
            ("LINEABOVE", (0, -num_total_rows), (-1, -num_total_rows), 1, colors.black),
            ("LINEBELOW", (0, -3), (-1, -3), 1, colors.black),
            ("LINEBELOW", (0, -2), (-1, -2), 1, colors.black),
            ("LINEBELOW", (0, -1), (-1, -1), 1, colors.black),
            ("LINEAFTER", (1, -num_total_rows), (1, -1), 1, colors.black),
            ("LINEAFTER", (2, -num_total_rows), (2, -1), 1, colors.black),
            ("FONTNAME", (1, -num_total_rows), (1, -1), "Helvetica-Bold"),
        ])

    table.setStyle(TableStyle(style_commands))
    return table


def generate_pdf(estimate_id):
    second_page_used = False
    db = next(get_db()) 
    estimate = db.query(Estimate).options(
        joinedload(Estimate.advertiser),
        joinedload(Estimate.estimate_items)).filter(Estimate.id == estimate_id).first()
    print("DEBUG: Estimate fetched =>", estimate)
    if estimate is None:
        return "Estimate not found"

    os.makedirs(estimate.pdf_path, exist_ok=True)
    pdf_filename = os.path.join(estimate.pdf_path, estimate.filename)

    campaign = {
    'name': estimate.campaign_name,
    'start_date': estimate.campaign_start_date.strftime("%d-%m-%Y"),
    'end_date': estimate.campaign_end_date.strftime("%d-%m-%Y"),
    }

    print(estimate.advertiser.address)
    advertiser_address_lines = str(estimate.advertiser.address).splitlines()

    advertiser = {
    'name': estimate.advertiser.name,
    'gstin': estimate.advertiser.gstin,
    'address': advertiser_address_lines,
    }
    agency = {
        'name_for_header': 'Auburn Digital Solutions Private Limited',
        'name_for_sign': 'Auburn Digital Solutions Pvt Ltd',
        'name_short': 'Auburn Digital Solutions',
        'address_one_line': 'Unit No 22, 2nd Floor, Der Deutsche Parkz, '
                            'Subhash Nagar Road Bhandup West, Mumbai - 400078.',
        'contact_one_line': 'Contact: +91 98204 22222',
        'website': 'www.auburnsolutions.com',
        'email': 'accounts@auburnsolutions.com',
        'logo_path': 'pdf/files/Agency/Auburn/auburn_logo.jpg',
        'stamp_path': 'pdf/files/Agency/Auburn/auburn_stamp.jpg',
        'GSTIN': '27AALCA5168M1Z3'
    }                   

    c = Canvas(pdf_filename, pagesize=A4)
    width, height = A4

    border_margin = 20
    FOOTER_HEIGHT = 40  # reserve space for agency footer
    draw_page_border(c, width, height, border_margin)
    draw_footer(c, width, border_margin, agency)
    c.setLineWidth(1)  
    c.setLineWidth(1)  
    

    logo = ImageReader(agency['logo_path'])
    agency_stamp = ImageReader(agency['stamp_path'])

    logo_width = 105  
    logo_height = 53  
    logo_x = border_margin  
    logo_y = height - border_margin - logo_height 
    c.drawImage(logo, logo_x, logo_y, width=logo_width, height=logo_height, mask='auto')

    heading_text = agency['name_for_header']
    c.setFont("Helvetica-Bold", 22)
    heading_y = logo_y
    heading_x = (width / 2) - (c.stringWidth(heading_text, "Helvetica-Bold", 14) / 2) - 30
    c.drawString(heading_x, heading_y, heading_text)

    line_y = heading_y - 40
    c.setStrokeColor(colors.black)
    c.setLineWidth(1)
    c.line(border_margin, line_y, width - border_margin, line_y)

    estimate_text = "ADVERTISER ESTIMATE"
    c.setFont("Helvetica-Bold", 8)
    estimate_y = line_y - 10

    estimate_x = (width / 2) - (c.stringWidth(estimate_text, "Helvetica-Bold", 10) / 2)
    c.drawString(estimate_x, estimate_y, estimate_text)

    underline_y = estimate_y - 3
    underline_width = c.stringWidth(estimate_text, "Helvetica-Bold", 8)
    c.line(estimate_x, underline_y, estimate_x + underline_width, underline_y)

    left_margin = border_margin + 5
    details_y = estimate_y - 20

    right_margin = width - border_margin - 140

    c.setFont("Helvetica-Bold", 8)
    c.drawString(left_margin, details_y, "Estimate Number")
    c.setFont("Helvetica", 8)
    estimate_number_text = estimate.estimate_number_text

    c.drawString(left_margin + 100, details_y, f":  {estimate_number_text}")
    
    c.setFont("Helvetica-Bold", 8)
    c.drawString(right_margin - 20, details_y, "Date")
    c.setFont("Helvetica", 8)
    today_str = date.today().strftime("%d-%m-%Y")
    c.drawString(right_margin + 70, details_y, f":  {today_str}")

    details_y -= 12

    c.setFont("Helvetica-Bold", 8)
    c.drawString(left_margin, details_y, "Advertiser Name")
    c.setFont("Helvetica", 8)
    c.drawString(left_margin + 100, details_y, f":  {advertiser['name']}")

    details_y -= 12
    c.setFont("Helvetica-Bold", 8)
    c.drawString(left_margin, details_y, "Campaign Name")
    c.setFont("Helvetica", 8)
    c.drawString(left_margin + 100, details_y, f":  {estimate.campaign_name}")

    c.setFont("Helvetica-Bold", 8)
    c.drawString(right_margin - 20, details_y-12, "Campaign Start Date")
    c.setFont("Helvetica", 8)
    c.drawString(right_margin + 70, details_y-12, f":  {campaign['start_date']}")

    c.setFont("Helvetica-Bold", 8)
    c.drawString(right_margin - 20, details_y-24, "Campaign End Date")
    c.setFont("Helvetica", 8)
    c.drawString(right_margin + 70, details_y-24, f":  {campaign['end_date']}")

    details_y -= 14
    c.setFont("Helvetica-Bold", 8)
    c.drawString(left_margin, details_y, "Advertiser Address:")
    c.setFont("Helvetica", 8)
    details_y -= 12
    for line in advertiser['address']:
        clean_line = line.strip()
        if clean_line:
            wrapped_lines = textwrap.wrap(clean_line, width=80)
            for wrapped in wrapped_lines:
                c.drawString(left_margin, details_y, wrapped)
                details_y -= 12

    details_y -= 5
    c.setFont("Helvetica-Bold", 8)
    c.drawString(left_margin, details_y, "GSTIN")
    c.setFont("Helvetica-Bold", 8)
    c.drawString(left_margin + 100, details_y, f":  {advertiser['gstin']}")
    details_y -= 15


    # Prepare table data rows
    item_rows = []
   
    for idx, estimate_item in enumerate(estimate.estimate_items, 1):
        total_amount = 0
        if estimate_item.type == "media":
            media_amount = estimate_item.estimate_amount
            agency_fee = estimate_item.media_agency_fee
            total_amount = media_amount + agency_fee
        elif estimate_item.type in ["retainer", "one_time"]:
            total_amount = estimate_item.estimate_amount

        service_name = estimate_item.agency_service_name

        # Override 'Other' with relevant remark field based on type
        if estimate_item.type == "retainer" and service_name == "Other" and estimate_item.retainer_remark:
            service_name = estimate_item.retainer_remark.strip()
        elif estimate_item.type == "one_time" and estimate_item.one_time_particular:
            service_name = estimate_item.one_time_particular.strip()

        item_rows.append([idx, service_name, f"{total_amount:,.2f}"])


    subtotal_str = format_in_indian_style(estimate.gross_total)
    igst_str = format_in_indian_style(estimate.gst_amount)
    total_str = format_in_indian_style(estimate.net_total)

    #Table data construction using helper function
    table_data1 = get_pdf_table_data(
        [["Sl. no.", "Particulars", "Amount"]],
        ["center", "center", "center"],
        [True]  
    )

    table_data3 = get_pdf_table_data(
        [["Sub Total", "", subtotal_str],
        ["IGST - 18% (Output Tax)", "", igst_str],
        ["Total Payable", "", total_str]],
        ["center", "right", "left"],
        [False, True, True]
    )


    #Prepare full item tablr
    col_widths = get_col_widths(width, border_margin, [0.10, 0.60, 0.30])
    item_table_data = get_pdf_table_data(item_rows, ["center", "left", "left"], [False] * len(item_rows))
   # Measure available space below details
    available_space = details_y - border_margin - FOOTER_HEIGHT - 20


    # Create full data (header + item rows)
    header_data = get_pdf_table_data([["Sl. no.", "Particulars", "Amount"]], ["center"] * 3, [True])
    item_data = get_pdf_table_data(item_rows, ["center", "left", "left"], [False] * len(item_rows))
    table_data_all = header_data + item_data

    # Measure row heights one by one
    row_heights = get_item_row_heights(table_data_all, col_widths)

    # Build split: fit only rows that don’t overflow available space
    fitting_rows = []
    fitting_borders = []
    used_height = 0

    for i, row in enumerate(table_data_all):
        row_height = row_heights[i]
        if used_height + row_height > available_space:
            break
        fitting_rows.append(row)
        fitting_borders.append([1, 1, 1])
        used_height += row_height

    # Split remaining rows
    remaining_rows = table_data_all[len(fitting_rows):]
    remaining_borders = [[1, 1, 1]] * len(remaining_rows)

    # Summary block
    table_data_summary = table_data3
    summary_border_data = [[2, 1]] * 3
    summary_table = create_table(table_data_summary, col_widths, summary_border_data)
    _, summary_height = summary_table.wrapOn(c, width, height)

    if not remaining_rows:
        # All rows fit on one page with summary
        full_data = fitting_rows + table_data_summary
        full_border = fitting_borders + summary_border_data
        full_table = create_table(full_data, col_widths, full_border)
        safe_y = details_y - used_height - summary_height - 20
        full_table.wrapOn(c, width, height)
        full_table.drawOn(c, border_margin, safe_y)
        terms_start_y = safe_y - 20
    else:
        # First page: only fitting rows
        table_page1 = create_table(fitting_rows, col_widths, fitting_borders)
        safe_y = details_y - used_height - 20
        table_page1.wrapOn(c, width, height)
        table_page1.drawOn(c, border_margin, safe_y)

        # New page for remaining rows + summary
        add_page_number(c, c.getPageNumber(), None, width, border_margin)
        c.showPage()
        page_states.append(dict(c.__dict__))
        draw_page_border(c, width, height, border_margin)
        draw_footer(c, width, border_margin, agency)
        second_page_used = True

        table_page2 = create_table(remaining_rows + table_data_summary, col_widths, remaining_borders + summary_border_data, apply_header_style=False)
        table_page2.wrapOn(c, width, height)
        second_table_height = table_page2._height

        page2_y = height - second_table_height - border_margin - 40
        table_page2.drawOn(c, border_margin, page2_y)
        terms_start_y = page2_y - 20




    c.setFont("Helvetica-Bold", 10)
    c.drawString(border_margin + 10, terms_start_y, "Terms & Conditions")
    terms_start_y -= 15
    c.setFont("Helvetica", 8)
    terms = [
        "1. Agency Fees applicable for the overall nett spends. (If above mentioned spends is not done fees will basis pro-rata).",

        f"2. Campaign will be started only after this document is signed, stamped, and emailed back to {agency['name_for_sign']} "
        "representative.",

        f"3. The reports/screenshots shared by {agency['name_for_sign']} along with supportings will be considered as "
        f"the final proof of delivery and the invoicing would be done based on that.",

        "4. The Advertiser will share the creative material for the campaign.",

        "5. In case the campaign is stopped in between the campaign period due to unforeseen circumstances then the "
        "payments will be made pro-rata for CPM and CPC buys. Full payment would be required for fixed spots, section "
        "buyouts, mailers and sponsorships.",

        "6. Bill shall be raised on a monthly basis / after the campaign ends and payment will be due 30 days from "
        "date of the bill. A late payment fee of 2% per month would be levied over and above the invoice post 30 days."
    ]

    for line in terms:
        if terms_start_y < border_margin + FOOTER_HEIGHT + 20:

            add_page_number(c, c.getPageNumber(), None, width, border_margin)
            c.showPage() 
            page_states.append(dict(c.__dict__)) 
            second_page_used = True
            draw_page_border(c, width, height, border_margin)
            draw_footer(c, width, border_margin, agency)
            terms_start_y = height - border_margin - FOOTER_HEIGHT - 10

            c.setFont("Helvetica-Bold", 10)
            c.drawString(border_margin + 10, terms_start_y, "Terms & Conditions")
            terms_start_y -= 15
            c.setFont("Helvetica", 8) 

        wrapped_lines = textwrap.wrap(line, width=145)  
        for wrapped_line in wrapped_lines:
            c.drawString(border_margin + 10, terms_start_y, wrapped_line)
            terms_start_y -= 12 

        terms_start_y -= 12  

    terms_start_y -= 20
    if terms_start_y < border_margin + FOOTER_HEIGHT + 20:

        add_page_number(c, c.getPageNumber(), None, width, border_margin)
        c.showPage() 
        page_states.append(dict(c.__dict__))
        second_page_used = True 
        draw_page_border(c, width, height, border_margin)
        draw_footer(c, width, border_margin, agency)
        terms_start_y = height - border_margin - FOOTER_HEIGHT - 10




    #Check if enough space is available for the footer block (:nearly 140 px)
    if terms_start_y < border_margin + FOOTER_HEIGHT + 100:
        add_page_number(c, c.getPageNumber(), None, width, border_margin)
        c.showPage()
        page_states.append(dict(c.__dict__))
        second_page_used = True
        draw_page_border(c, width, height, border_margin)
        draw_footer(c, width, border_margin, agency)
        terms_start_y = height - border_margin - FOOTER_HEIGHT - 10


    # If footer was printed on a new page, ensure we record that
    if terms_start_y > border_margin + 200 and not second_page_used:
        second_page_used = True

    
    # Split final footer content
    final_info_top = [
        "Credit Period : 30 Days",
        "SAC Code : 998361",
        f"GST No. : {agency['GSTIN']}",
        "Advertiser Signature and Stamp"
    ]

    final_info_bottom = [
        "Agency Contact",
        f"( For {agency['name_for_sign']} )",
        advertiser['name'],
        agency['address_one_line'],
        f"{agency['website']} | {agency['contact_one_line']}"
    ]

  
    c.setFont("Helvetica-Bold", 10)
    for line in final_info_top:
        c.drawString(border_margin + 10, terms_start_y, line)
        terms_start_y -= 15

    #space needed ~110px
    if terms_start_y < border_margin + 110:
        add_page_number(c, c.getPageNumber(), None, width, border_margin)

        c.showPage()
        page_states.append(dict(c.__dict__))
        second_page_used = True
        draw_page_border(c, width, height, border_margin)
        draw_footer(c, width, border_margin, agency)
        terms_start_y = height - border_margin - FOOTER_HEIGHT - 10


    #final info bottom
    stamp_width = 100
    stamp_height = 50
    stamp_x = width - border_margin - stamp_width - 10

    c.setFont("Helvetica-Bold", 10)
    c.drawString(stamp_x, terms_start_y, final_info_bottom[0])  # Agency Contact
    terms_start_y -= 15
    c.drawString(stamp_x - 85, terms_start_y, final_info_bottom[1])  

    terms_start_y -= stamp_height + 10
    c.drawImage(agency_stamp, stamp_x, terms_start_y, width=stamp_width, height=stamp_height, mask='auto')

    terms_start_y -= 10
    c.setFont("Helvetica-Bold", 10)
    c.drawString(border_margin + 10, terms_start_y, final_info_bottom[2])  # Advertiser name

    terms_start_y -= 20
    c.setFont("Helvetica", 8)
    #c.drawCentredString(width / 2, terms_start_y, final_info_bottom[3]) 
    #c.drawCentredString(width / 2, terms_start_y - 12, final_info_bottom[4])  

    c.setLineWidth(1)
    #c.line(border_margin, terms_start_y + 15, width - border_margin, terms_start_y + 15)
    #c.line(border_margin, terms_start_y - 20, width - border_margin, terms_start_y - 20)

    # Print full footer at bottom of last page

    total_pages = len(page_states) + 1  # include final page


    c.save()
    print(f"PDF saved as {pdf_filename}")


if __name__ == "__main__":
    generate_pdf(1)