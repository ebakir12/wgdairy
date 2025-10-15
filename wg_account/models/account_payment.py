# -*- coding: utf-8 -*-

from odoo import fields, models, _


class AccountPayment(models.Model):
    _inherit = 'account.payment'

    is_customer_deposit = fields.Boolean("Is a Customer Deposit?")

    def action_post(self):
        for payment in self.filtered(lambda p: p.payment_type == 'inbound' and p.is_customer_deposit):
            customer_deposite_account_id = payment.company_id.account_customer_deposit_id.id
            if not customer_deposite_account_id:
                continue
            destination_account_id = payment.destination_account_id
            deposite_lines = payment.move_id.line_ids.filtered(lambda line: line.account_id == destination_account_id)
            if deposite_lines:
                deposite_lines.account_id = customer_deposite_account_id
        return super().action_post()

    def _get_aml_default_display_name_list(self):
        values = super()._get_aml_default_display_name_list()
        if self.is_customer_deposit:
            for i, (key, val) in enumerate(values):
                if key == 'label':
                    values[i] = (key, _("Customer Deposit"))
                    break
        return values
