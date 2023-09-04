
{
    'name': 'Hide Po / So',
    'summary': 'Hide Po / So',
    'author': "ITSS , Memy Mostafa",
    'company': 'ITSS',
    'website': "http://www.itss-c.com",
    'version': '13.0.0.1.0',
    'category': '',
    'license': 'AGPL-3',
    'sequence': 1,
    'depends': [
         'base',
        'sale_management',
        'sale',
        'purchase',
        'account',
    ],
    'data': [
        'views/purchase_order.xml',
        'views/sale_order.xml',
        'views/account_move.xml',
    ],
    'demo': [
        # 'demo/',
    ],
    'installable': True,
    'application': True,
    'auto_install': False,
}

