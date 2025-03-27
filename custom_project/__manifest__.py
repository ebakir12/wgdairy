# -*- coding: utf-8 -*-
{
    'name': "custom_project",

    'summary': "Short (1 phrase/line) summary of the module's purpose",

    'description': """
Long description of module's purpose
    """,

    'author': "My Company",
    'website': "https://www.yourcompany.com",

    # Categories can be used to filter modules in modules listing
    # Check https://github.com/odoo/odoo/blob/15.0/odoo/addons/base/data/ir_module_category_data.xml
    # for the full list
    'category': 'Uncategorized',
    'version': '0.1',

    # any module necessary for this one to work correctly
    'depends': ['base', 'project', 'industry_fsm'],

    # always loaded
    'data': [
        'security/ir.model.access.csv',
        'views/project_project_view.xml',
        'views/order_point.xml',
        # 'views/hide_snooze_button.xml'
    ],

    'assets': {
        'web.assets_backend': [
            'custom_project/static/src/xml/hide_snooze_button.xml',
            'custom_project/static/src/js/snooze.js',

        ],
    },

}
