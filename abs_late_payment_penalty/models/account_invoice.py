# -*- coding: utf-8 -*-
#################################################################################
#
#    Odoo, Open Source Management Solution
#    Copyright (C) 2021-today Ascetic Business Solution <www.asceticbs.com>
#
#    This program is free software: you can redistribute it and/or modify
#    it under the terms of the GNU Affero General Public License as
#    published by the Free Software Foundation, either version 3 of the
#    License, or (at your option) any later version.
#
#    This program is distributed in the hope that it will be useful,
#    but WITHOUT ANY WARRANTY; without even the implied warranty of
#    MERCHANTABILITY or FITNESS FOR A PARTICULAR PURPOSE.  See the
#    GNU Affero General Public License for more details.
#
#    You should have received a copy of the GNU Affero General Public License
#    along with this program.  If not, see <http://www.gnu.org/licenses/>.
#
#################################################################################
from odoo import api, fields, models, _
from datetime import date, datetime
from dateutil.relativedelta import relativedelta
import logging

_logger = logging.getLogger(__name__)

# inherit AccountMove class.
class AccountMove(models.Model):
    _inherit = "account.move"

    penalty_source_invoice_id = fields.Many2one('account.move')
    penalty = fields.Selection([('fixed', 'Penalty Amount'),
                                ('penalty_percentage', 'Penalty Percentage'), ],
                               string='Penalty',
                               related='invoice_payment_term_id.penalty_type_id.penalty', store=1
                               )

    percentage_of_penalty = fields.Float("Penalty Percentage", digits='Account',
                                         compute='compute_percentage_and_amount')
    fixed_amount = fields.Float("Penalty Amount", compute='compute_percentage_and_amount')
    penalty_type_id = fields.Many2one('penalty.type', string='Penalty Type',
                                      related='invoice_payment_term_id.penalty_type_id', readonly=0)

    def compute_percentage_and_amount(self):
        for rec in self:
            if rec.penalty == 'fixed':
                rec.fixed_amount = rec.invoice_payment_term_id.penalty_type_id.fixed_amount
                rec.percentage_of_penalty = 0.0
            else:
                rec.percentage_of_penalty = rec.invoice_payment_term_id.penalty_type_id.percentage_of_penalty
                rec.fixed_amount = 0.0

    invoice_date_due_after_month = fields.Date()
    is_penalty = fields.Boolean()
    invoice_date_due = fields.Date(readonly=False)

    # create function for late payment penalty.
    def late_payment_penalty(self):
        today_date = date.today()
        product = self.env.ref('abs_late_payment_penalty.penalty_product')
        # ir_property_obj = self.env['ir.property']
        # inc_acc = ir_property_obj._get('property_account_income_categ_id', 'product.category')
        inc_acc = product.categ_id.property_account_income_categ_id
        account_move_obj = self.search([])
        invoice_ids = account_move_obj.filtered(lambda inv: inv.state == 'posted' and inv.payment_state == 'not_paid' and inv.penalty and inv.invoice_date_due and not inv.is_penalty)
        penalty_ids = account_move_obj.filtered(lambda inv: inv.is_penalty)
        _logger.info('-----Existing Invoices: %s', invoice_ids)
        if invoice_ids:
            batch_count = 0
            for invoice_id in invoice_ids:
                invoice_line_name = 'Late Payment Penalty for ' + invoice_id.name
                invoice_penalty = invoice_id.invoice_payment_term_id.penalty_type_id.penalty
                batch_count += 1
                invoice_dict = {}
                if not invoice_id.invoice_date_due_after_month:
                    invoice_id.invoice_date_due_after_month = invoice_id.invoice_date_due
                while invoice_id.invoice_date_due_after_month < today_date:
                    if not self._penalty_exist(recs=penalty_ids, date=invoice_id.invoice_date_due_after_month, invoice=invoice_id):                        
                        if invoice_id.penalty == 'fixed':
                            _logger.info('-----Penalty Amount: %s', invoice_id.fixed_amount)
                            invoice_dict = {
                                'partner_id': invoice_id.partner_id.id,
                                'invoice_date': invoice_id.invoice_date_due_after_month,
                                'move_type': 'out_invoice',
                                'penalty_source_invoice_id': invoice_id.id,
                                'is_penalty': True,
                                'invoice_line_ids': [(0, 0, {
                                    'product_id': product.id,
                                    'price_unit': invoice_id.fixed_amount,
                                    'account_id': inc_acc.id,
                                    'name': invoice_line_name,
                                })],
                            }
                        if invoice_id.penalty == 'penalty_percentage':
                            penalty_cal_percentage = (invoice_id.amount_residual * invoice_id.percentage_of_penalty) / 100
                            penalty_cal_percentage = penalty_cal_percentage if penalty_cal_percentage >= invoice_penalty.min_percentage_penalty else invoice_penalty.min_percentage_penalty
                            _logger.info('-----Penalty Amount: %s', penalty_cal_percentage)
                            invoice_dict = {
                                'partner_id': invoice_id.partner_id.id,
                                'invoice_date': invoice_id.invoice_date_due_after_month,
                                'move_type': 'out_invoice',
                                'penalty_source_invoice_id': invoice_id.id,
                                'is_penalty': True,
                                'invoice_line_ids': [(0, 0, {
                                    'product_id': product.id,
                                    'price_unit': penalty_cal_percentage,
                                    'account_id': inc_acc.id,
                                    'name': invoice_line_name,
                                })],
                            }
                        if invoice_dict:                            
                            _logger.info('-----Create Penalty Invoice: %s', invoice_dict)
                            invoice = self.create(invoice_dict)
                    else:
                        _logger.info('-----Penalty Invoice already exists')
                    months_diff = self._get_months_diff(d1=invoice_id.invoice_date_due_after_month, d2=invoice_id.invoice_date_due)
                    invoice_id.invoice_date_due_after_month = invoice_id.invoice_date_due + relativedelta(months=months_diff + 1)
                #Commit after 200 records    
                if batch_count % 200 == 0:
                    self.env.cr.commit()
            #final commit        
            self.env.cr.commit()

    def _penalty_exist(self, date, recs, invoice):
        if recs and date and any(recs.filtered(lambda inv: inv.penalty_source_invoice_id == invoice and inv.invoice_date_due.year == date.year and inv.invoice_date_due.month == date.month)):
            return True
        return False

    def _get_months_diff(self, d1, d2):
        r = relativedelta(datetime.strptime(str(d1), '%Y-%m-%d'), datetime.strptime(str(d2), '%Y-%m-%d'))
        no_of_months_diff = r.months + (12 * r.years)
        return no_of_months_diff
