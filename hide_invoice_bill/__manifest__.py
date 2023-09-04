
{
    'name': 'Hide Invoice Bill',
    'summary': 'Hide Invoice Bill',
    'author': "ITSS , Memy Mostafa",
    'company': 'ITSS',
    'website': "http://www.itss-c.com",
    'version': '16.0.0.1.0',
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
        'views/purchase_order.xml',
    ],
    'demo': [
    ],
    'installable': True,
    'application': True,
    'auto_install': False,
}

