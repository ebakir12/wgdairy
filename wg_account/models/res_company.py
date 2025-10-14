# -*- coding: utf-8 -*-

from odoo import fields, models


class ResCompany(models.Model):
    _inherit = 'res.company'

    account_customer_deposit_id = fields.Many2one("account.account")
