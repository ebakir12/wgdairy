
{
    'name': 'WG: Field Service',
    'author': "Hibou Corp. <hello@hibou.io>",
    'website': "https://hibou.io/",
    'version': '17.0.1.0.0',
    'category': 'Uncategorized',
    'license': 'AGPL-3',
    'sequence': 1,
    'depends': [
        'industry_fsm',
        'web_map',
    ],
    'data': [
        'views/project_task_views.xml',
    ],
    'assets': {
        'web.assets_backend': [
            'wg_industry_fsm/static/src/**/*',
        ],
    },
    'installable': True,
    'application': True,
    'auto_install': False,
}

