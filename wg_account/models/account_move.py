# -*- coding: utf-8 -*-

from collections import defaultdict

from odoo import Command
from odoo import fields, models, api


class AccountMove(models.Model):
    _inherit = 'account.move'

    customer_deposit_amount = fields.Monetary(compute="_compute_customer_deposit_amount")

    def _get_customer_deposit_amount(self):
        move_lines = self.env["account.move.line"].search_read([
            '|', ('parent_state', '=', 'posted'),
            '&', ('parent_state', '=', 'draft'), ('move_type', '=', 'out_invoice'),
            '|', ('partner_id', 'child_of', self.partner_id.ids),
            ('partner_id', 'parent_of', self.partner_id.ids),
            ('account_id', 'in', self.company_id.account_customer_deposit_id.ids),
        ], ['balance'])
        balance = sum([line.get('balance', 0) for line in move_lines])
        return abs(balance) if balance < 0 else 0

    @api.depends("state", "partner_id", "amount_residual")
    def _compute_customer_deposit_amount(self):
        customer_deposit_by_partner = defaultdict(float)
        for move in self:
            customer_deposit_amount = 0
            if move.state == 'draft' and move.partner_id and move.amount_residual:
                if move.partner_id not in customer_deposit_by_partner:
                    customer_deposit_by_partner[move.partner_id] = move._get_customer_deposit_amount()
                customer_deposit_amount = customer_deposit_by_partner[move.partner_id]
            move.customer_deposit_amount = customer_deposit_amount

    def action_use_customer_deposit(self):
        self.ensure_one()
        self._compute_customer_deposit_amount()
        if self.amount_residual and self.customer_deposit_amount and self.company_id.account_customer_deposit_id:
            cutsomer_deposite_line = self.invoice_line_ids.filtered(lambda line: line.is_cutsomer_deposite_line)
            if cutsomer_deposite_line:
                cutsomer_deposite_line = cutsomer_deposite_line[0]
                cutsomer_deposite_line.price_unit = -min(self.amount_residual + abs(cutsomer_deposite_line.price_unit), self.customer_deposit_amount)
            else:
                self.write({
                    "invoice_line_ids": [Command.create({
                        'name': 'Deposits Utilization',
                        'quantity': 1,
                        'price_unit': -min(self.amount_residual, self.customer_deposit_amount),
                        'tax_ids': [],
                        'account_id': self.company_id.account_customer_deposit_id.id,
                        'is_cutsomer_deposite_line': True,
                        'sequence': 100,
                    })]
                })
        return True
