
{
    'name': 'Add Customer and Vendor ID',
    'summary': 'Add Customer and Vendor ID',
    'author': "ITSS , Ahmed Ragab",
    'company': 'ITSS',
    'website': "http://www.itss-c.com",
    'version': '17.0.0.1.0',
    'category': 'Sales',
    'license': 'AGPL-3',
    'sequence': 1,
    'depends': [
        'base',
        'account',
    ],
    'data': [
        'views/res_partner_views.xml',
    ],
    'demo': [
        # 'demo/',
    ],
    'installable': True,
    'application': True,
    'auto_install': False,
}

