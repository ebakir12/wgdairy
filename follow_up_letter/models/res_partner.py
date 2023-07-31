# -*- coding: utf-8 -*-
# Part of Odoo. See LICENSE file for full copyright and licensing details.

from odoo import api, fields, models, _
from dateutil.relativedelta import relativedelta
from datetime import datetime, timedelta


class ResPartner(models.Model):
    _inherit = 'res.partner'

    def _get_included_unreconciled_aml_ids(self):
        self.ensure_one()
        date_now=fields.Date.today()
        date_now=date_now.replace(day=1)
        date_before_month=date_now-relativedelta(months=1)
        next_month = date_now.replace(day=28) + timedelta(days=4)
        date_after_month = next_month - timedelta(days=next_month.day)
        return self.unreconciled_aml_ids.filtered(lambda aml:  aml.blocked and aml.date_maturity>=date_before_month and aml.date_maturity<=date_after_month)