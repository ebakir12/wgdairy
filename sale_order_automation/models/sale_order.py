from odoo import api, fields, models, _
from odoo.exceptions import ValidationError


class SaleOrder(models.Model):
    _inherit = "sale.order"

    warehouse_id = fields.Many2one("stock.warehouse", related="team_id.warehouse_id")

    def _validate_analytic_distribution(self):
        """Validate that all order lines have analytic distribution with location"""
        for line in self.order_line:
            if line.display_type in ("line_section", "line_note"):
                continue

            product_name = (
                line.product_id.name
                if line.product_id and line.product_id.name
                else line.name or "Unknown Product"
            )

            if not line.analytic_distribution:
                raise ValidationError(
                    _(
                        'Order line "%s" must have analytic distribution configured. Please set the analytic distribution for this line and save the order before confirming.'
                    )
                    % product_name
                )

            has_valid_location = False
            location_accounts = []

            for account_id, percentage in line.analytic_distribution.items():
                if percentage and percentage > 0:
                    try:
                        if "," in str(account_id):
                            account_ids = [
                                int(id.strip()) for id in str(account_id).split(",")
                            ]
                        else:
                            account_ids = [int(account_id)]

                        for acc_id in account_ids:
                            analytic_account = self.env[
                                "account.analytic.account"
                            ].browse(acc_id)
                            if analytic_account and analytic_account.exists():
                                account_name = (
                                    analytic_account.name.upper()
                                    if analytic_account.name
                                    else ""
                                )
                                if any(
                                    keyword in account_name
                                    for keyword in [
                                        "LOCATION",
                                        "BRANCH",
                                        "CRESTON",
                                        "JONESVILLE",
                                    ]
                                ):
                                    has_valid_location = True
                                    location_accounts.append(analytic_account.name)
                                    break
                    except (ValueError, TypeError):
                        continue

                if has_valid_location:
                    break

            if not has_valid_location:
                raise ValidationError(
                    _(
                        'Order line "%s" must have a valid location/branch assigned in analytic distribution with percentage greater than 0. Current distribution: %s. Please ensure a location (like Creston, Jonesville, etc.) is assigned with a percentage > 0.'
                    )
                    % (product_name, line.analytic_distribution)
                )

    def action_confirm_so(self):
        self._validate_analytic_distribution()

        for order in self:
            order.action_confirm()
            warehouse = order.warehouse_id
            if warehouse.is_delivery_set_to_done and order.picking_ids:
                for picking in self.picking_ids:
                    picking.state = "assigned"
                    for move in picking.move_ids:
                        move.quantity = move.product_uom_qty
                    picking._autoconfirm_picking()
                    # picking.action_set_quantities_to_reservation()
                    # picking.action_confirm()
                    # It's performed down
                    # picking._action_done()
                    for move_line in picking.move_ids_without_package:
                        move_line.quantity = move_line.product_uom_qty
                    picking._action_done()
                    picking.button_validate()
                    # for mv_line in picking.move_ids.mapped('move_line_ids'):
                    # if not mv_line.quantity and mv_line.reserved_qty or mv_line.reserved_uom_qty:
                    # mv_line.quantity = mv_line.reserved_qty or mv_line.reserved_uom_qty
            if warehouse.create_invoice and not order.invoice_ids:
                order._create_invoices()
            if warehouse.validate_invoice and order.invoice_ids:
                for invoice in order.invoice_ids:
                    invoice.action_post()
