from odoo import models, api


class PurchaseOrder(models.Model):
    _inherit = 'purchase.order'

    def button_approve(self, force=False):
        for order in self:
            order.order_line.with_context(validate_analytic=True)._validate_analytic_distribution()
        return super().button_approve(force=force)
