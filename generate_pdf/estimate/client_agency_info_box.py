from generate_pdf.common.two_in_one_rect_box import draw_two_in_one_rect_box


def draw_client_estimate_block(c, start_y):
    left_lines = [
        "Client’s Bill-To Address,",
        "Adhook Marketing",
        "01, Samrudhi Bunglow, Next To Siddhatek CHS, Pandurangm Anant Nagar, Phoolpada Road, Virar - 401305.",
        "",
        "Brand: Paid Media",
        "Client E-mail: amit@upstreetmarketing.com",
        "Client PAN: GHJKP4526T",
        "Client GSTIN: 27HHJOLP14523D1Z1",
        "Campaign Title: Paid Media Campaign",
        "Campaign Duration: 30 days",
    ]
    right_lines = [
        "Estimate No.: ADS/EST/2026/0001",
        "Estimate Date: 24-03-2026",
        "",
        "Agency Address:",
        "Auburn Digital Solutions Pvt. Ltd.,",
        "Unit No.: 22, 2nd Floor, Der Deutsche Parkz,",
        "Beside Nahur Railway Station, Nahur (West),",
        "Mumbai – 400 078, Maharashtra.",
        "Agency GSTIN: 27BBLKHS7895C7Z1",
        "Client PO Ref.: Rahul Kumar",
    ]
    current_y = draw_two_in_one_rect_box(c, start_y, left_lines, right_lines)
    return current_y