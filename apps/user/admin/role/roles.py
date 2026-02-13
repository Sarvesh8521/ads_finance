ROLES = [
    {
        "id": 1,
        "name": "Super Admin",
        "permissions": [
            "super_admin_rights"
        ],
    },

    {
        "id": 2,
        "name": "Finance",
        "permissions": [
            "admin_rights", "create_record", "read_agency_records", "read_agency_ro", "submit_release_amount",
            "approve_release_amount", "reject_release_amount", "upload_purchase_order",
            "update_release_order_payment", "download_unapproved_release_order",
            "finance_approve_release_order", "edit_release_order", "approve_insertion_order",
            "approve_release_amount", "create_insertion_order", "admin_approve_release_amount"
        ],
    },

    {
        "id": 3,
        "name": "Admin",
        "permissions": [
            "admin_rights", "create_record", "read_agency_records", "read_agency_ro", "submit_release_amount",
            "approve_release_amount", "reject_release_amount", "upload_purchase_order",
            "update_release_order_payment", "download_unapproved_release_order",
            "finance_approve_release_order", "edit_release_order", "approve_insertion_order",
            "approve_release_amount", "create_insertion_order", "admin_approve_release_amount"
        ],
    },

    {
        "id": 4,
        "name": "Team Lead",
        "permissions": [
            "read_team_records", "read_team_ro", "approve_release_amount", "reject_release_amount",
            "edit_release_order", "approve_estimate", "approve_insertion_order"
        ],
    },

    {
        "id": 5,
        "name": "User",
        "permissions": [
            "create_record", "read_records", "read_ro", "upload_purchase_order",
            "submit_release_amount", "edit_release_order", "read_insertion_orders",
            "create_insertion_order", "edit_insertion_order", "edit_estimate",
            "create_release_order"
        ],
    },


]
