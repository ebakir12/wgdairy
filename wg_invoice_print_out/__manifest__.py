
{
    'name': 'Edit Invoice Print Out',
    'summary': 'Edit Header In Invoice Print Out',
    'author': "ITSS , Memy Mostafa",
    'company': 'ITSS',
    'website': "http://www.itss-c.com",
    'version': '16.0.0.1.0',
    'category': 'Accounting/Accounting',
    'license': 'AGPL-3',
    'sequence': 1,
    'depends': [
        'base',
        'web',
        'account',
    ],
    'data': [
        # 'security/ir.model.access.csv',
        # 'report/',
        # 'wizard/',
        'views/invoice_inherit_report.xml',
        # 'data/',
    ],
    'demo': [
        # 'demo/',
    ],
    'installable': True,
    'application': True,
    'auto_install': False,
}

