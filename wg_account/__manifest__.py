
{
    'name': 'WG: Account',
    'author': "Hibou Corp. <hello@hibou.io>",
    'website': "https://hibou.io/",
    'version': '17.0.1.0.0',
    'category': 'Sale',
    'license': 'AGPL-3',
    'sequence': 1,
    'depends': [
        'base',
        'account',
        'sale',
        'purchase',
    ],
    'data': [
        'security/ir.model.access.csv',
        'data/server_actions.xml',
        'views/res_config_settings_views.xml',
        'views/account_payment_views.xml',
        'views/res_partner_views.xml',
        'views/account_move_views.xml',
        'wizard/analytic_distribution_wizard_views.xml',
    ],
    'installable': True,
    'application': True,
    'auto_install': False,
}

