
{
    'name': 'return_and_credit_note',
    'summary': 'return_and_credit_note',
    'author': "ITSS , Abdelrahman Ragab",
    'company': 'ITSS',
    'website': "http://www.itss-c.com",
    'version': '16.0.0.1.0',
    'category': 'sales',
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
    ],
    'installable': True,
    'application': True,
    'auto_install': False,
}

