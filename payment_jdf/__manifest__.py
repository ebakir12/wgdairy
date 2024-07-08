# -*- coding: utf-8 -*-
# Part of Odoo. See COPYRIGHT & LICENSE files for full copyright and licensing details.

{
    'name': 'Backend Payment Provider: John Deere Financial',
    'version': '17.0.0.0.0',
    'category': 'Accounting/Payment Providers',
    'summary': 'Payment Provider: Backend John Deere Implementation',
    'author': 'Synconics Technologies Pvt. Ltd.',
    'website': 'https://synconics.com/',
    'description': """
    Odoo Backend Integration with John Deere Financial Payment Gateway
    Odoo Backend Integration with John Deere Financial Payment Provider
    Backend Payment Provider: John Deere Financial
John Deere Financial integration backend payment
United States payment gateway integration
Canada payment gateway integration
John Deere Financial Payment Provider
John Deere Financial Payment Provider
Payment John Deere Financial
John Deere Financial
accept payment
api integration
united states
UK payment gateway integration
Europe payment gateway integration
Australia payment gateway integration
visa solution
Inventory
Account
invoice
taxes
supplier
customer
journal entries
currencies
contact
integration
Import
Export
Payment followup
followup
payment reminder
reminder
payment collection
collect payment
Payment over due
overdue payment
over due
payment
customer
customer payment
customer payment overdue
overdue customer payment
customer overdue payment reminder
customer overdue payment followup
mail
payment reminder mail
due days
payment due
due payment
scheduler
analysis
followup analysis
Accounting & Auditing Terms
accounting
accounting concepts
financial management
marginal benefit
letter of credit
asset
revenue
buyer
amount due
due amount
demand
cash
cash on delivery
deferred payment
period
duration
provision
cash flow
enterpreneur
monitoring
sale
feedback
requirement
effectiveness
following
auditing
audit
management
contract management
payment
payment term
accounting
connector
product
    """,
    'depends': [
        'account', 'payment', 'account_payment'
    ],
    'data': [
        'data/payment_jdb_dbc_data.xml',
        'data/payment_provider_data.xml',
        'security/ir.model.access.csv',
        'views/payment_provider_views.xml',
        'views/account_invoice_view.xml',
        'views/payment_jdf_dbc_view.xml',
        'wizard/account_payment_register_view.xml',
    ],
    'external_dependencies': {
        'python': ['xmltodict']
    },
    'demo': [],
    'images': [],
    'license': 'OPL-1',
    'post_init_hook': 'post_init_hook',
    'uninstall_hook': 'uninstall_hook',
    'installable': True,
    'application': False,
    'auto_install': False,
}
