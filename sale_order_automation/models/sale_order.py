from odoo import api, fields, models, exceptions


class SaleOrder(models.Model):
    _inherit = "sale.order"

    warehouse_id = fields.Many2one("stock.warehouse", related="team_id.warehouse_id")

    def action_confirm_so(self):
        for order in self:
            # Trigger analytic distribution validation before confirming
            for line in order.order_line:
                line.with_context(validate_analytic=True)._validate_distribution(
                    company_id=order.company_id.id,
                    product=line.product_id.id,
                    account=(
                        line.account_id.id if hasattr(line, "account_id") else False
                    ),
                    business_domain="invoice",
                )

            order.action_confirm()
            warehouse = order.warehouse_id
            if warehouse.is_delivery_set_to_done and order.picking_ids:
                for picking in self.picking_ids:
                    picking.state = "assigned"
                    for move in picking.move_ids:
                        move.quantity = move.product_uom_qty
                    picking._autoconfirm_picking()
                    for move_line in picking.move_ids_without_package:
                        move_line.quantity = move_line.product_uom_qty
                    picking._action_done()
                    picking.button_validate()
            if warehouse.create_invoice and not order.invoice_ids:
                order._create_invoices()
            if warehouse.validate_invoice and order.invoice_ids:
                for invoice in order.invoice_ids:
                    invoice.action_post()
