{
    'name': 'purchase order line inout field',
    'summary': 'add num in/out moves and on hand/forcasted quantities from product in purchase order line ',
    'author': "ITSS ,Ahmed Mustafa",
    'company': 'ITSS',
    'website': "http://www.itss-c.com",
    'version': '16.0.0.15.0',
    'category': 'other',
    'license': 'AGPL-3',
    'sequence': 1,
    'depends': [
        'base',
        'purchase',
    ],
    'data': [
        'views/purchase_order.xml',
    ],
    'demo': [
        # 'demo/',
    ],
    'installable': True,
    'application': True,
    'auto_install': False,
}
