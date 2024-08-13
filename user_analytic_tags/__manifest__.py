# -*- coding: utf-8 -*-
{
    'name' : 'User Analytic Tags',
    'version' : '17.0.0.1.0',
    'author':'Odoo',
    'category': 'Sales',
    'maintainer': 'Odoo',
    'summary': """User Analytic Tags': """,
    'website': 'https://www.odoo.com/',
    'license': 'LGPL-3',
    'support':'info@odoo.com',
    'depends' : ['account','analytic'],
    'data': [
        'views/analytic.xml',
    ],
    
    'installable': True,
    'application': True,
    'auto_install': False,
    'images': ['static/description/main_screen.png'],

}
