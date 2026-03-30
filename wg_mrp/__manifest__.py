{
    'name': 'WG: MRP',
    'author': "Hibou Corp. <hello@hibou.io>",
    'website': "https://hibou.io/",
    'version': '17.0.1.0.0',
    'category': 'Manufacturing',
    'license': 'AGPL-3',
    'sequence': 1,
    'depends': [
        'mrp_account',
    ],
    'data': [
        'security/ir.model.access.csv',
        'views/res_config_settings_views.xml',
        'wizard/mrp_cost_warning_wizard_views.xml',
    ],
    'installable': True,
    'application': True,
    'auto_install': False,
}
