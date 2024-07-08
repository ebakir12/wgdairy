
{
    'name': 'return_and_credit_notes',
    'summary': 'Return And Credit Notes',
    'author': "ITSS , Abdelrahman Ragab",
    'company': 'ITSS',
    'website': "http://www.itss-c.com",
    'version': '17.0.0.1.0',
    'category': '',
    'license': 'AGPL-3',
    'sequence': 1,
    'depends': [
        'base',
        'sale',
        'stock',
        'account',
    ],
    'data': [
        'views/sale_order.xml',
        'views/account_move.xml',
        # 'security/ir.model.access.csv',
        # 'report/',
        # 'wizard/',
        # 'views/',
        # 'data/',
    ],
    'demo': [
        # 'demo/',
    ],
    'installable': True,
    'application': True,
    'auto_install': False,
}

