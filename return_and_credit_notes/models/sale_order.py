from odoo import api, fields, models, exceptions, _

from odoo.exceptions import ValidationError, UserError


class SaleOrder(models.Model):
    _inherit = "sale.order"

    account_move_ids = fields.Many2many(
        string="Credit Note",
        comodel_name="account.move",
        copy=False,
    )
    credit_note_count = fields.Integer(
        compute="_compute_credit_note_count",
        string="Credit Note Count",
        copy=False,
    )
    is_srvice = fields.Boolean(
        default=False,
        compute="compute_is_srvice",
    )
    is_delivered = fields.Boolean(
        default=False, copy=False, compute="compute_is_delivered"
    )

    @api.depends("order_line")
    def compute_is_delivered(self):
        for rec in self:
            if sum(rec.order_line.mapped("qty_delivered")) > 0:
                rec.is_delivered = True
            else:
                rec.is_delivered = False

    def compute_is_srvice(self):
        type_list = []
        for rec in self:
            for line in rec.order_line:
                type_list.append(line.product_template_id.detailed_type)
            for t_list in type_list:
                if t_list != "service":
                    rec.is_srvice = True
            if not rec.is_srvice:
                rec.is_srvice = False

    def _compute_credit_note_count(self):
        account_move = self.env["account.move"].search(
            [("move_type", "=", "out_refund"), ("sale_order_id", "=", self.id)]
        )
        for rec in self:
            if account_move:
                rec.credit_note_count = len(account_move)
            else:
                rec.credit_note_count = 0

    def action_count_credit_note(self):
        account_move = self.env["account.move"].search(
            [("move_type", "=", "out_refund"), ("sale_order_id", "=", self.id)]
        )
        for rec in self:
            if account_move:
                view_tree = {
                    "name": _(" Credit Notes"),
                    "view_type": "form,tree",
                    "view_mode": "tree,form",
                    "res_model": "account.move",
                    "type": "ir.actions.act_window",
                    "domain": [("id", "in", account_move.ids)],
                }
                return view_tree

    def action_return_and_credit_note(self):
        # Validate analytic distribution before processing return
        for line in self.order_line:
            if hasattr(line, "_validate_distribution"):
                line.with_context(validate_analytic=True)._validate_distribution()

        stock_picking = self.picking_ids[0]
        return {
            "name": _("Reverse Transfer"),
            "view_mode": "form",
            "res_model": "stock.return.picking",
            "type": "ir.actions.act_window",
            "target": "new",
            "context": {
                "default_sale_id": self.id,
                "default_location_id": stock_picking.location_id.id,
                "default_picking_id": stock_picking.id,
                "validate_analytic": True,  # Add this context
            },
        }

    # @api.onchange('order_line')
    # def _check_exist_product_in_line(self):
    #     for sale in self:
    #         exist_product_list = []
    #         for line in sale.order_line:
    #             if line.product_id.id in exist_product_list:
    #                 raise ValidationError(
    #                     _('Instead of adding existing product, You can increase the quantity of this product'))
    #             exist_product_list.append(line.product_id.id)
