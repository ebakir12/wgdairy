from odoo import api, fields, models, exceptions, _

# /home/shoukr/odoo17/wgdairy16/return_and_credit_notes/models/stock_return_picking.py
from odoo.exceptions import ValidationError, UserError


class StockReturnPicking(models.TransientModel):
    _inherit = "stock.return.picking"

    sale_id = fields.Many2one("sale.order")

    def create_returns(self):
        # Validate analytic distribution on sale order lines first
        if self.sale_id:
            for line in self.sale_id.order_line:
                try:
                    line.with_context(validate_analytic=True)._validate_distribution(
                        company_id=self.sale_id.company_id.id,
                        product=line.product_id.id,
                        account=(
                            line.account_id.id if hasattr(line, "account_id") else False
                        ),
                        business_domain="invoice",
                    )
                except exceptions.ValidationError as e:
                    raise exceptions.ValidationError(
                        _("One or more lines require a 100% analytic distribution.")
                    ) from e

        result = super(StockReturnPicking, self).create_returns()
        account_move = self.env["account.move"].sudo()
        res = []
        for line in self.product_return_moves:
            res.append(
                (
                    0,
                    0,
                    {
                        "product_id": line.product_id.id,
                        "quantity": line.quantity,
                        "product_uom_id": line.uom_id.id,
                    },
                )
            )
        if self.sale_id:
            record = account_move.create(
                {
                    "move_type": "out_refund",
                    "partner_id": self.sale_id.partner_id.id,
                    "invoice_date": fields.Date.today(),
                    "invoice_date_due": fields.Date.today(),
                    "invoice_line_ids": res,
                    "sale_order_id": self.sale_id.id,
                }
            )
            for rec in self.product_return_moves:
                for sale_line in self.sale_id.order_line:
                    if (
                        rec.product_id.product_tmpl_id.id
                        == sale_line.product_template_id.id
                    ):
                        if rec.quantity > sale_line.qty_delivered:
                            raise ValidationError(
                                "the returned quantity more than delivered quantity"
                            )
            for rec in self.product_return_moves:
                for line in self.sale_id.picking_ids.filtered(
                    lambda picking: picking.state != "done"
                ).move_line_ids_without_package:
                    if rec.product_id.id == line.product_id.id:
                        line.qty_done = rec.quantity
            self.sale_id.picking_ids.filtered(
                lambda picking: picking.state != "done"
            ).button_validate()
            record.action_post()
            self.sale_id.account_move_ids = [(6, 0, record.ids)]
        return result
