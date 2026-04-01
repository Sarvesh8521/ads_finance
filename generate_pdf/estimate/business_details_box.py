from generate_pdf.common.business_details_box import draw_business_details_box


def draw_estimate_business_details_box(c, start_y):
    lines = [
        "HSN/ SAC: 998361",
        "CIN No.: U72300MH2013PTC240709",
        "PAN No.: AALCA5168M",
        "GST No.: 27AALCA5168M3Z1",
        "State Code: 27",
        "State: Maharashtra",
    ]
    return draw_business_details_box(c, start_y, lines)
