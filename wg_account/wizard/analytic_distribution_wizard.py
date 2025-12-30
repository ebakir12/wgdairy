# -*- coding: utf-8 -*-

from odoo import models, fields, api, _
from odoo.exceptions import UserError


class AnalyticDistributionWizard(models.TransientModel):
    _name = 'analytic.distribution.wizard'
    _inherit = 'analytic.mixin'
    _description = 'Apply Analytic Distribution to Lines'

    sale_order_ids = fields.Many2many("sale.order")
    purchase_order_ids = fields.Many2many("purchase.order")
    move_ids = fields.Many2many("account.move")

    def action_apply_distribution(self):
        if not self.sale_order_ids and not self.purchase_order_ids and not self.move_ids:
            raise UserError(_("Distribution only applied on selected Sale, Purchase or Moves."))

        if self.sale_order_ids.order_line:
            self._add_analytic_distribution(self.sale_order_ids.order_line)
        if self.purchase_order_ids.order_line:
            self._add_analytic_distribution(self.purchase_order_ids.order_line)

        move_line_ids = self.move_ids.line_ids.filtered(lambda line: line.parent_state == 'draft' and line.display_type == 'product')
        if move_line_ids:
            self._add_analytic_distribution(move_line_ids)

        return {'type': 'ir.actions.act_window_close'}

    def _add_analytic_distribution(self, record_lines):
        """Additive merge of analytic_distribution"""
        for line in record_lines:
            analytic_distribution = dict(line.analytic_distribution or {})
            for analytic_id, value in (self.analytic_distribution or {}).items():
                analytic_distribution[analytic_id] = analytic_distribution.get(analytic_id, 0) + value
            line.analytic_distribution = analytic_distribution
