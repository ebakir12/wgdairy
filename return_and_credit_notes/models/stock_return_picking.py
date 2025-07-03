from odoo import api, fields, models, exceptions, _

from odoo.exceptions import ValidationError, UserError


class StockReturnPicking(models.TransientModel):
    _inherit = "stock.return.picking"

    sale_id = fields.Many2one("sale.order")

    def create_returns(self):
        if self.sale_id:
            for line in self.sale_id.order_line:
                if line.display_type:
                    continue

                line.with_context(validate_analytic=True)._validate_distribution(
                    company_id=self.sale_id.company_id.id,
                    product=line.product_id.id,
                    account=(
                        line.account_id.id if hasattr(line, "account_id") else False
                    ),
                    business_domain="invoice",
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

        result = super(StockReturnPicking, self).create_returns()

        if self.sale_id:
            invoice_lines = []
            for line in self.product_return_moves:
                sale_line = self.sale_id.order_line.filtered(
                    lambda sl: sl.product_id.product_tmpl_id.id
                    == line.product_id.product_tmpl_id.id
                )[:1]

                if sale_line:
                    invoice_lines.append(
                        (
                            0,
                            0,
                            {
                                "product_id": line.product_id.id,
                                "quantity": line.quantity,
                                "product_uom_id": line.uom_id.id,
                                "price_unit": sale_line.price_unit,
                                "discount": sale_line.discount,
                                "tax_ids": [(6, 0, sale_line.tax_id.ids)],
                                "sale_line_ids": [(4, sale_line.id)],
                                "analytic_distribution": sale_line.analytic_distribution,
                            },
                        )
                    )

            if invoice_lines:
                credit_note = (
                    self.env["account.move"]
                    .sudo()
                    .create(
                        {
                            "move_type": "out_refund",
                            "partner_id": self.sale_id.partner_id.id,
                            "invoice_date": fields.Date.today(),
                            "invoice_date_due": fields.Date.today(),
                            "invoice_line_ids": invoice_lines,
                            "ref": f"Return of {self.sale_id.name}",
                            "invoice_origin": self.sale_id.name,
                        }
                    )
                )

                credit_note.action_post()

                self.sale_id.write({"invoice_ids": [(4, credit_note.id)]})

        return result
