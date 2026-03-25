from generate_pdf.common.two_in_one_rect_box import draw_two_in_one_rect_box
from generate_pdf.common.text_lines import wrap_text_lines
from generate_pdf.common.page import width, border_margin


def draw_client_estimate_block(c, start_y, estimate, created_by):
    print(estimate.campaign_start_date)
    print(estimate.campaign_end_date)
    campaign_duration = (estimate.campaign_end_date - estimate.campaign_start_date).days + 1
    estimate_date = estimate.creation_date.strftime("%d-%m-%Y")
    left_lines = [
        "Client’s Bill-To Address,",
        f"{estimate.advertiser.name}",
        f"{estimate.advertiser.address}",
        "",
        "Brand: ",
        "Client E-mail: ",
        "Client PAN: ",
        f"Client GSTIN: {estimate.advertiser.gstin}",
        f"Campaign Title: {estimate.campaign_name}",
        f"Campaign Duration: {campaign_duration} days",
    ]

    right_lines = [
        f"Estimate No.: {estimate.estimate_number_text}",
        f"Estimate Date: {estimate_date}",
        "",
        "Agency Address:",
        "Auburn Digital Solutions Pvt. Ltd.,",
        "Unit No.: 22, 2nd Floor, Der Deutsche Parkz,",
        "Beside Nahur Railway Station, Nahur (West),",
        "Mumbai – 400 078, Maharashtra.",
        "Agency GSTIN: 27BBLKHS7895C7Z1",
        f"Client PO Ref.: {created_by.name}",
    ]
    padding = 8
    block_width = width - (2 * border_margin)
    available_width = (block_width / 2) - (2 * padding)
    wrapped_left = wrap_text_lines(c, left_lines, available_width)
    wrapped_right = wrap_text_lines(c, right_lines, available_width)
    if len(wrapped_left) > len(wrapped_right):
        wrapped_right = wrapped_right[0:2] + [""]*(len(wrapped_left) - len(wrapped_right)) + wrapped_right[2:]
    current_y = draw_two_in_one_rect_box(c, start_y, wrapped_left, wrapped_right)
    return current_y