# -*- coding: utf-8 -*-
# Part of Odoo. See COPYRIGHT & LICENSE files for full copyright and licensing details.

from odoo import fields, models


class PaymentToken(models.Model):
    _inherit = 'payment.token'

    cpn = fields.Char('CPN', copy=False, help="Credit Plan Number")
    dbc_id = fields.Many2one('payment.jdf.dbc', default=lambda self: self.env.ref('payment_jdf.payment_jdf_dbc_purchase', raise_if_not_found=False), string='DBC', copy=False, help="Descriptive Billing Code")
