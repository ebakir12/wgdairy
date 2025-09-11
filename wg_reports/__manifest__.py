
{
    'name': 'WG: Reports',
    'author': "Hibou Corp. <hello@hibou.io>",
    'website': "https://hibou.io/",
    'version': '17.0.1.0.0',
    'category': 'Sale',
    'license': 'AGPL-3',
    'sequence': 1,
    'depends': [
        'sale',
        'sale_stock',
        'purchase',
        'purchase_stock',
    ],
    'data': [
        'views/sale_order_line_report_views.xml',
        'views/purchase_order_line_report_views.xml',
    ],
    'installable': True,
    'application': True,
    'auto_install': False,
}

