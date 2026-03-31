import json
from generate_pdf.common.items_table import draw_ro_io_items_table


def draw_io_items_table(c, start_y, release_order):
    items = json.loads(release_order.insertion_items)
    next_y = draw_ro_io_items_table(c, start_y, items)
    return next_y