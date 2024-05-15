
{
    'name': 'Hide Create from Line In po And So',
    'summary': 'WG Hide Create From Line In po And So',
    'author': "ITSS , Memy Mostafa",
    'company': 'ITSS',
    'website': "http://www.itss-c.com",
    'version': '17.0.0.1.0',
    'category': 'Sales / Purchase',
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
        'security/groups.xml',
        'views/sale_order.xml',
        'views/purchase_order.xml',
        'views/account_move.xml',
    ],
    'demo': [
        # 'demo/',
    ],
    'installable': True,
    'application': True,
    'auto_install': False,
}

