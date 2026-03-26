from num2words import num2words
from generate_pdf.common.numbers import lac_format
from generate_pdf.common.page import width, border_margin
from generate_pdf.common.table import get_pdf_table_data, draw_table


def draw_estimate_table(c, start_y, estimate):
    table_items = []
    total_agency_fee = 0
    total_estimate_amount = 0
    for idx, estimate_item in enumerate(estimate.estimate_items, 1):
        total_amount = 0
        if estimate_item.type == "media":
            media_amount = estimate_item.estimate_amount
            agency_fee = estimate_item.media_agency_fee
            total_amount = media_amount + agency_fee
            total_agency_fee += agency_fee
            estimate_amount = media_amount
        elif estimate_item.type in ["retainer", "one_time"]:
            estimate_amount = estimate_item.estimate_amount
        else:
            continue
        total_estimate_amount += estimate_amount
        service_name = estimate_item.agency_service_name

        # Override 'Other' with relevant remark field based on type
        if estimate_item.type == "retainer" and service_name == "Other" and estimate_item.retainer_remark:
            service_name = estimate_item.retainer_remark.strip()
        elif estimate_item.type == "one_time" and estimate_item.one_time_particular:
            service_name = estimate_item.one_time_particular.strip()
        table_items.append([f"Towards the cost of {service_name}", lac_format(estimate_amount)])

    subtotal_before_tax = total_estimate_amount + total_agency_fee
    cgst = subtotal_before_tax * 9 / 100
    sgst = subtotal_before_tax * 9 / 100
    grand_total = subtotal_before_tax + cgst + sgst


    header_rows = get_pdf_table_data(
        [["Particulars/ Description", "Amount (NET)"]],
        ["center", "center"],
        [True, True])
    item_rows = get_pdf_table_data(table_items, ["left", "left"],
                                   [True, True])

    summary_rows = get_pdf_table_data(
        ([["Agency Fee", lac_format(total_agency_fee)]] if total_agency_fee > 0 else []) + [
        ["Sub-Total before tax", lac_format(subtotal_before_tax)],
        ["CGST - 9%", lac_format(cgst)],
        ["SGST - 9%", lac_format(sgst)],
        ["Grand Total", lac_format(grand_total)]
    ],
        ["right", "left"],
        [True, True]
    )
    table_rows = header_rows + item_rows
    table_width = width - (2 * border_margin)
    col_widths = [table_width * 0.7, table_width * 0.3]
    next_y = draw_table(c, start_y, table_rows, col_widths, [1, 1], True)
    next_y = draw_table(c, next_y, summary_rows, col_widths, [1, 1], False)
    return next_y
