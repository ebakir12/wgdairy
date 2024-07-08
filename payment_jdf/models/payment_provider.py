# -*- coding: utf-8 -*-
# Part of Odoo. See COPYRIGHT & LICENSE files for full copyright and licensing details.

from odoo import api, fields, models, _
from odoo.exceptions import UserError, ValidationError


class PaymentProvider(models.Model):
    _inherit = 'payment.provider'

    code = fields.Selection(
        selection_add=[('jdf', 'John Deere Financial')], ondelete={'jdf': 'set default'})
    terminal_id = fields.Char('Terminal ID')
    merchant_number = fields.Char('Merchant Number')
    request_url = fields.Char(string='Request URL', default='https://connect2cert.deere.com/POS/services/TransactionBroker/')

    def _compute_feature_support_fields(self):
        """ Override of `payment` to enable additional features. """
        super()._compute_feature_support_fields()
        # support_manual_capture values: full_only and partial
        self.filtered(lambda p: p.code == 'jdf').update({
            'support_tokenization': False,
            'support_manual_capture': 'partial',
        })


class PaymentJDFDBC(models.Model):
    _name = 'payment.jdf.dbc'
    _description = 'Payment JDF DBC'

    name = fields.Char(string='DBC', required=True)
    description = fields.Char('Description')