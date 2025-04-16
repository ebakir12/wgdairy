{
    "name": "Sales Order Assignees",
    "version": "1.0",
    "category": "Sales",
    "summary": "Add extra custom field to Sales Order form",
    "description": """
        This module adds a new custom field before the Sales Team field in the Sales Order "Other Info" tab.
    """,
    "website": "https://connectedgateway.com/",
    "depends": ["base", "sale", "project", "sale_project", "account"],
    "data": [
        "views/sale_order_views.xml",
        "views/account_move_views.xml",
        "views/report_invoice_inherit.xml",
        "views/sale_order_templates.xml",
    ],
    "installable": True,
    "application": False,
    "auto_install": False,
    "license": "LGPL-3",
}
