from odoo import models, fields, api


class AccountMove(models.Model):
    _inherit = "account.move"

    task_user_ids = fields.Many2many("res.users", "Assignee", store=True, readonly=True)

    @api.model
    def create(self, vals):
        res = super().create(vals)
        if res.invoice_origin:
            sale_order = self.env["sale.order"].search(
                [("name", "=", res.invoice_origin)], limit=1
            )
            if sale_order:
                res.task_user_ids = [(6, 0, sale_order.task_user_ids.ids)]
        return res
