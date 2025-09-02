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
        date_now = date_now.replace(day=1)
        date_before_month = date_now - relativedelta(months=1)
        next_month = date_now.replace(day=28) + timedelta(days=4)
        date_after_month = next_month - timedelta(days=next_month.day)
        res = res.filtered(lambda aml: aml.invoice_date and (aml.invoice_date >= date_before_month and aml.invoice_date <= date_after_month))
        return res

    def _get_invoices_to_print(self, options):
        unreconciled_items = self._get_included_unreconciled_aml_ids()
        _logger.warning(unreconciled_items)
        invoices_to_print = unreconciled_items.move_id.filtered(lambda l: l.is_invoice(include_receipts=True))
        _logger.warning(invoices_to_print)
        return invoices_to_print
        _logger.warning('_get_invoices_to_print')
        _logger.warning(options)
        # self.ensure_one()
        # if not options:
        #     options = {}

        # invoices_to_print_old = self._get_included_unreconciled_aml_ids().move_id.filtered(
        #     lambda l: l.is_invoice(include_receipts=True))
        # _logger.warning('filtered invoices to print')
        # _logger.warning(invoices_to_print_old)

        # invoices_to_print = self._get_included_unreconciled_aml_ids()
        # _logger.warning('unfiltered invoices to print')
        # _logger.warning(invoices_to_print)
        
        # if options.get('manual_followup'):
        #     _logger.warning('manual_followup')
        #     # For manual reminders, only print invoices with the selected attachments
        #     manual_result = invoices_to_print.filtered(lambda inv: inv.message_main_attachment_id.id in options.get('attachment_ids'))
        #     _logger.warning('manual_result')
        #     _logger.warning(manual_result)
        #     return manual_result
        
        # return invoices_to_print
