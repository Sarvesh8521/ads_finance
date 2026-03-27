from generate_pdf.common.one_rect_box import draw_single_rect_block
from generate_pdf.common.text_lines import wrap_text_lines
from generate_pdf.common.page import width, border_margin


def draw_campaign_info_box(c, next_y, release_order):
    campaign_end_date_str = release_order.estimate.campaign_end_date.strftime("%d-%m-%Y")
    campaign_start_date_str = release_order.estimate.campaign_start_date.strftime("%d-%m-%Y")
    lines = [
        f"Campaign Title: {release_order.estimate.campaign_name}",
        f"Advertiser: {release_order.advertiser_name}",
        f"Publisher: {release_order.vendor_name}",
        f"Campaign Duration: {campaign_start_date_str} to {campaign_end_date_str}",
    ]
    padding = 8
    block_width = width - (2 * border_margin)
    available_width = block_width - (2 * padding)

    wrapped_lines = wrap_text_lines(
        c,
        lines,
        available_width,
        font_name="Helvetica-Bold",
        font_size=9
    )
    next_y = next_y + 10
    next_y = draw_single_rect_block(c, next_y, wrapped_lines)
    return next_y