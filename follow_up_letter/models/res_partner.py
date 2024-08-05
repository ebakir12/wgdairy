# -*- coding: utf-8 -*-
# Part of Odoo. See LICENSE file for full copyright and licensing details.

from odoo import api, fields, models, _
from dateutil.relativedelta import relativedelta
from datetime import datetime, timedelta
import logging
_logger = logging.getLogger(__name__)

class ResPartner(models.Model):
    _inherit = 'res.partner'

    def _get_included_unreconciled_aml_ids(self):
        res = super(ResPartner, self)._get_included_unreconciled_aml_ids()
        date_now = fields.Date.today()
        _logger.warning(date_now)
        date_now = date_now.replace(day=1)
        _logger.warning(date_now)
        date_before_month = date_now - relativedelta(months=1)
        _logger.warning(date_before_month)
        next_month = date_now.replace(day=28) + timedelta(days=4)
        _logger.warning(next_month)
        date_after_month = next_month - timedelta(days=next_month.day)
        _logger.warning(date_after_month)
        _logger.info(res)
        res = res.filtered(lambda aml: aml.date_maturity >= date_before_month and aml.date_maturity <= date_after_month)
        _logger.info(res)
        return res

    def _get_invoices_to_print(self, options):
        _logger.warning('_get_invoices_to_print')
        _logger.warning('self')
        _logger.warning(self)
        _logger.warning('options')
        _logger.warning(options)
        invoices_to_print = self._get_included_unreconciled_aml_ids()
        _logger.warning('invoices_to_print')
        _logger.warning(invoices_to_print)
        return invoices_to_print

