from odoo import api, fields, models, exceptions, _

from odoo.exceptions import ValidationError, UserError


class StockReturnPicking(models.TransientModel):
    _inherit = "stock.return.picking"

    sale_id = fields.Many2one('sale.order')

    def create_returns(self):
        result = super(StockReturnPicking, self).create_returns()
        account_move = self.env['account.move'].sudo()
        res = []
        for line in self.product_return_moves:
            res.append((0, 0, {
                'product_id': line.product_id.id,
                'quantity': line.quantity,
                'product_uom_id': line.uom_id.id,
            }))

        if self.sale_id:
            record = account_move.create({
                'move_type': 'out_refund',
                'partner_id': self.sale_id.partner_id.id,
                'invoice_date': fields.Date.today(),
                'invoice_date_due': fields.Date.today(),
                'invoice_line_ids': res,
                'sale_order_id': self.sale_id.id,
            })
            for rec in self.product_return_moves:
                for sale_line in self.sale_id.order_line:
                    if rec.product_id.product_tmpl_id.id == sale_line.product_template_id.id:
                        if rec.quantity > sale_line.qty_delivered:
                            raise ValidationError("the returned quantity more than delivered quantity")
            for rec in self.product_return_moves:
                for line in self.sale_id.picking_ids.filtered(
                        lambda picking: picking.state != 'done').move_line_ids_without_package:
                    if rec.product_id.id == line.product_id.id:
                        line.qty_done = rec.quantity
            self.sale_id.picking_ids.filtered(lambda picking: picking.state != 'done').button_validate()
            record.action_post()
            self.sale_id.account_move_ids = [(6, 0, record.ids)]
        return result
