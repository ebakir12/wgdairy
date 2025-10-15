# -*- coding: utf-8 -*-

from odoo import models, _


class ResPartner(models.Model):
    _inherit = 'res.partner'

    def action_open_customer_deposite_lines(self):
        self.ensure_one()
        return {
            'name': _("Customer Deposit Balance"),
            'type': 'ir.actions.act_window',
            'view_mode': 'tree',
            'view_id': self.env.ref('account.view_move_line_tree').id,
            'res_model': "account.move.line",
            'domain': [
                ('partner_id', 'child_of', self.id),
                ('account_id', 'in', self.env.company.account_customer_deposit_id.ids),
            ],
            'context': {
                'create': False,
                'delete': False,
                'search_default_posted': True,
            },
            'target': 'current',
        }
