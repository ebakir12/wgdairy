
{
    'name': 'WG l follow up letter',
    'summary': 'WG l follow up letter',
    'author': "ITSS , Muhammad Shaban",
    'company': 'ITSS',
    'website': "http://www.itss-c.com",
    'version': '17.0.0.1.0',
    'category': 'Accounting',
    'license': 'AGPL-3',
    'sequence': 1,
    'depends': [
        'base',
        'account',
        'account_followup'
    ],
    'data': [
        # 'security/ir.model.access.csv',
        # 'report/',
        # 'wizard/',
        'views/report_followup.xml',
        # 'data/',
    ],
    'demo': [
        # 'demo/',
    ],
    'installable': True,
    'application': True,
    'auto_install': False,
}

