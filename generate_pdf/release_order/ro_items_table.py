import json
from num2words import num2words
from generate_pdf.common.numbers import lac_format
from generate_pdf.common.page import width, border_margin
from generate_pdf.common.table import get_pdf_table_data, draw_table


def draw_ro_items_table(c, start_y, release_order):
    items = json.loads(release_order.release_items)
    table_items = []
    media_cost_total = 0
    media_cost_with_gst_total = 0
    for item in items:
        media_cost = float(item["media_cost"])
        media_cost_total += media_cost
        media_cost_with_gst = media_cost + (media_cost * 0.18)
        media_cost_with_gst_total += media_cost_with_gst
        table_items.append([
            item["particulars"],
            lac_format(media_cost),
        ])

    header_rows = get_pdf_table_data(
        [["Particulars/ Description", "Amount (NET)"]],
        ["center", "center"],
        [True, True])
    item_rows = get_pdf_table_data(table_items, ["left", "left"],
                                   [True, True])
    summary_rows = get_pdf_table_data(
        [["Total", lac_format(media_cost_total)]],
        ["right", "left"],
        [True, True]
    )
    table_rows = header_rows + item_rows
    table_width = width - (2 * border_margin)
    col_widths = [table_width * 0.7, table_width * 0.3]
    next_y = draw_table(c, start_y, table_rows, col_widths, [1, 1], True)
    next_y = draw_table(c, next_y, summary_rows, col_widths, [1, 1], False)
    return next_y