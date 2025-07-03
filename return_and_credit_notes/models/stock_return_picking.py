from odoo import api, fields, models, exceptions, _
from odoo.exceptions import ValidationError, UserError


class StockReturnPicking(models.TransientModel):
    _inherit = "stock.return.picking"

    sale_id = fields.Many2one("sale.order")

    def create_returns(self):
        result = super(StockReturnPicking, self).create_returns()

        if self.sale_id:
            self._create_credit_note_with_analytics()

        return result

    def _create_credit_note_with_analytics(self):
        """Create credit note with analytic distribution copied from sale order lines"""
        account_move = self.env["account.move"].sudo()
        invoice_lines = []

        self._validate_return_quantities()

        for return_line in self.product_return_moves:
            sale_line = self._find_sale_order_line(return_line.product_id)

            if sale_line:
                invoice_line_vals = {
                    "product_id": return_line.product_id.id,
                    "quantity": return_line.quantity,
                    "product_uom_id": return_line.uom_id.id,
                    "price_unit": sale_line.price_unit,
                    "name": sale_line.name,
                    "account_id": sale_line.product_id.property_account_income_id.id
                    or sale_line.product_id.categ_id.property_account_income_categ_id.id,
                    "sale_line_ids": [(4, sale_line.id)],  # Link to original sale line
                }

                if sale_line.analytic_distribution:
                    invoice_line_vals["analytic_distribution"] = (
                        sale_line.analytic_distribution.copy()
                    )

                invoice_lines.append((0, 0, invoice_line_vals))

        if not invoice_lines:
            raise ValidationError(
                _("No valid return lines found to create credit note.")
            )

        credit_note = account_move.create(
            {
                "move_type": "out_refund",
                "partner_id": self.sale_id.partner_id.id,
                "invoice_date": fields.Date.today(),
                "invoice_date_due": fields.Date.today(),
                "invoice_line_ids": invoice_lines,
                "invoice_origin": self.sale_id.name,  # Link to original sale order
                "ref": f"Return for {self.sale_id.name}",
            }
        )

        self._update_picking_quantities()

        credit_note.action_post()

        # Link the credit note to the sale order
        self.sale_id.write({"account_move_ids": [(4, credit_note.id)]})

        return credit_note

    def _find_sale_order_line(self, product):
        """Find the corresponding sale order line for a product"""
        for sale_line in self.sale_id.order_line:
            if sale_line.product_id == product:
                return sale_line
        return None

    def _validate_return_quantities(self):
        """Validate that return quantities don't exceed delivered quantities"""
        for return_line in self.product_return_moves:
            sale_line = self._find_sale_order_line(return_line.product_id)
            if sale_line and return_line.quantity > sale_line.qty_delivered:
                raise ValidationError(
                    _(
                        "The returned quantity (%.2f) for product '%s' exceeds the delivered quantity (%.2f)"
                    )
                    % (
                        return_line.quantity,
                        return_line.product_id.name,
                        sale_line.qty_delivered,
                    )
                )

    def _update_picking_quantities(self):
        """Update picking quantities for non-done pickings"""
        for return_line in self.product_return_moves:
            for move_line in self.sale_id.picking_ids.filtered(
                lambda picking: picking.state != "done"
            ).move_line_ids_without_package:
                if return_line.product_id.id == move_line.product_id.id:
                    move_line.qty_done = return_line.quantity

        non_done_pickings = self.sale_id.picking_ids.filtered(
            lambda picking: picking.state != "done"
        )
        if non_done_pickings:
            non_done_pickings.button_validate()
