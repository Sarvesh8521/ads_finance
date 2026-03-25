from num2words import num2words
from apps.helpers.number_formating import lac_format
from generate_pdf.common.page import width, border_margin
from generate_pdf.common.table import get_pdf_table_data, draw_table


def draw_estimate_table(c, start_y, estimate):
    table_items = []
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

        table_items.append([idx, service_name, lac_format(total_amount)])

    subtotal_str = lac_format(estimate.gross_total)
    igst_str = lac_format(estimate.gst_amount)
    total_str = lac_format(estimate.net_total)

    header_rows = get_pdf_table_data([["Sl. no.", "Particulars", "Amount"]], ["center"] * 3, [True])
    item_rows = get_pdf_table_data(table_items, ["center", "left", "left"],
                                   [False] * len(table_items))
    summary_rows = get_pdf_table_data([
        ["Sub Total", "", subtotal_str],
        ["IGST - 18% (Output Tax)", "", igst_str],
        ["Total Payable", "", total_str]
    ],
        ["center", "right", "left"],
        [False, True, True]
    )
    table_rows = header_rows + item_rows
    table_width = width - (2 * border_margin)
    col_widths = [table_width * 0.1, table_width * 0.6, table_width * 0.3]
    next_y = draw_table(c, start_y, table_rows, col_widths, [1, 1, 1], True)
    next_y = draw_table(c, next_y, summary_rows, col_widths, [0, 1, 1], False)
    return next_y
