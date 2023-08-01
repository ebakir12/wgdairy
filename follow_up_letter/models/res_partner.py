# -*- coding: utf-8 -*-
# Part of Odoo. See LICENSE file for full copyright and licensing details.

from odoo import api, fields, models, _
from dateutil.relativedelta import relativedelta
from datetime import datetime, timedelta


class ResPartner(models.Model):
    _inherit = 'res.partner'

    def _get_included_unreconciled_aml_ids(self):
        res = super(ResPartner, self)._get_included_unreconciled_aml_ids()
        date_now = fields.Date.today()
        date_now = date_now.replace(day=1)
        date_before_month = date_now - relativedelta(months=1)
        next_month = date_now.replace(day=28) + timedelta(days=4)
        date_after_month = next_month - timedelta(days=next_month.day)
        res = res.filtered(lambda aml: aml.date_maturity >= date_before_month and aml.date_maturity <= date_after_month)
        return res

    def _get_invoices_to_print(self, options):
        self.ensure_one()
        if not options:
             options = {}
        invoices_to_print = self._get_included_unreconciled_aml_ids().move_id.filtered(
            lambda l: l.is_invoice(include_receipts=True))
        return invoices_to_print

