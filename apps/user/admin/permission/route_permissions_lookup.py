ROUTE_PERMISSIONS_LOOKUP = {
    "/records": [["read_agency_records", "read_team_records", "read_records"]],

    "/record/{estimate_id}": [["read_agency_records", "read_team_records", "read_records"]],

    "/upload-purchase-orders": ["upload_purchase_order", ["read_agency_records", "read_team_records", "read_records"]],

    "/release-amounts": ["submit_release_amount", ["read_agency_records", "read_team_records", "read_records"]],

    "/release-amount-approvals": ["approve_release_amount",
                                  ["read_agency_records", "read_team_records", "read_records"]],

    "/estimate/create": "create_record",

    "/estimate/download/{estimate_id}": "download_estimate",

    "/purchase-order/create": "upload_purchase_order",

    "/purchase-order/create/{estimate_id}": "upload_purchase_order",

    "/insertion-order/create": "create_insertion_order",

    "/insertion-order/create/{estimate_id}": "create_insertion_order",

    "/release-order/team-approve": [["approve_release_amount", "admin_approve_release_amount"]],

    "/release-order/pending-team-approvals": [["approve_release_amount", "admin_approve_release_amount"]],

    "/release-order/team-approval/{release_order_id}": [["approve_release_amount", "admin_approve_release_amount"]],

    "/insertion-order/pending-cs-approvals": "approve_insertion_order",

    "/insertion-order/cs-approval/{insertion_order_id}": "approve_insertion_order",

    "/insertion-order/cs-approve": "approve_insertion_order",

    "/release-order/pending-payments": "update_release_order_payment",

    "/release-order/update-payment": "update_release_order_payment",

    "/release-order/finance-approve": "finance_approve_release_order",

    "/release-order/pending-finance-approvals": "finance_approve_release_order",

    "/release-order/finance-approval/{release_order_id}": "finance_approve_release_order",

    "/release-order/create/{release_order_id}": "create_release_order",

    "/release-order/create": "create_release_order",

    "/release-order/create-wo-io/{estimate_id}": "create_release_order",

    "/release-order/create-wo-io": "create_release_order",
}