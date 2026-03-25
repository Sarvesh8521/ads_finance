from generate_pdf.common.two_in_one_rect_box import draw_two_in_one_rect_box


def draw_client_estimate_block(c, start_y, estimate, created_by):
    print(estimate.campaign_start_date)
    print(estimate.campaign_end_date)
    campaign_duration = (estimate.campaign_end_date - estimate.campaign_start_date).days + 1
    estimate_date = estimate.creation_date.strftime("%d-%m-%Y"),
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
    current_y = draw_two_in_one_rect_box(c, start_y, left_lines, right_lines)
    return current_y