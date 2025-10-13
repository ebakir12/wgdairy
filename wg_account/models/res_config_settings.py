# -*- coding: utf-8 -*-

from odoo import fields, models


class ResConfigSettings(models.TransientModel):
    _inherit = 'res.config.settings'

    account_customer_deposit_id = fields.Many2one(
        "account.account",
        related="company_id.account_customer_deposit_id",
        readonly=False
    )
