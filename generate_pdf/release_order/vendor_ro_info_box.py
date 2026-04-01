from generate_pdf.common.two_in_one_rect_box import draw_two_in_one_rect_box
from generate_pdf.common.text_lines import wrap_text_lines
from generate_pdf.common.page import width, border_margin


def draw_vendor_ro_info_box(c, start_y,
                            release_order, type, approval_status,
                            approval_by=None
                            ):
    if release_order.finance_approval_status == 'approved':
        issue_date = release_order.finance_approval_date.strftime("%d-%m-%Y")
    else:
        issue_date =release_order.creation_date.strftime("%d-%m-%Y")
    left_lines = [
        f"{release_order.vendor.name}",
    ]
    vendor_address = release_order.vendor.address
    if vendor_address:
        left_lines.append(f"{vendor_address}")
    ro_no_text = (f"Purchase Order No.: {release_order.release_order_number_text}"
        if approval_status=='approved' else f"Insertion Order No.: {release_order.insertion_order_number_text}")
    right_lines = [
        (
            ro_no_text
            if type == 'release_order' else
            f"Insertion Order No.: {release_order.insertion_order_number_text}"
        ),
        f"Issue Date: {issue_date}",
        "Job No.: RFP",
        "Vendor Code: ---",
        "GST No.",
    ]
    if approval_by:
        if approval_status == 'pending':
            right_lines.append(f'Approved By: {approval_by.name}')


    padding = 8
    block_width = width - (2 * border_margin)
    available_width = (block_width / 2) - (2 * padding)
    wrapped_left = wrap_text_lines(c, left_lines, available_width)
    wrapped_right = wrap_text_lines(c, right_lines, available_width)
    if len(wrapped_left) > len(wrapped_right):
        wrapped_right = wrapped_right[0:2] + [""]*(len(wrapped_left) - len(wrapped_right)) + wrapped_right[2:]
    current_y = draw_two_in_one_rect_box(c, start_y, wrapped_left, wrapped_right)
    return current_y