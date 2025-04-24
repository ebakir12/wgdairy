from odoo import models, fields, api


class ProjectTask(models.Model):
    _inherit = "project.task"

    def write(self, vals):
        res = super().write(vals)
        if "user_ids" in vals:
            sale_orders = self.mapped("sale_line_id.order_id")
            for so in sale_orders:
                so._compute_task_user_ids()
                invoices = self.env["account.move"].search(
                    [("invoice_origin", "=", so.name)]
                )
                for inv in invoices:
                    inv.task_user_ids = [(6, 0, so.task_user_ids.ids)]
        return res
