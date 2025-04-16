from odoo import models, fields, api


class SaleOrder(models.Model):
    _inherit = "sale.order"

    task_user_ids = fields.Many2many(
        "res.users",
        string="Service Assignees",
        compute="_compute_task_user_ids",
        store=True,
        readonly=True,
    )

    @api.depends("tasks_ids.user_ids")
    def _compute_task_user_ids(self):
        for order in self:
            order.task_user_ids = order.tasks_ids.mapped("user_ids")

    def _prepare_invoice(self):
        invoice_vals = super(SaleOrder, self)._prepare_invoice()
        invoice_vals["task_user_ids"] = self.task_user_ids or False
        return invoice_vals
