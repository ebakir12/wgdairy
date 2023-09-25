from odoo import api, fields, models, exceptions, _


class StockReturnPicking(models.TransientModel):
    _inherit = "stock.return.picking"

    sale_id = fields.Many2one('sale.order')

    def create_returns(self):
        result = super(StockReturnPicking, self).create_returns()
        create_stock = self.env['account.move'].sudo()
        res = []
        for line in self.product_return_moves:
            res.append((0, 0, {
                'product_id': line.product_id.id,
                'quantity': line.quantity,
                'product_uom_id': line.uom_id.id,
            }))
        record = create_stock.create({
            'move_type': 'out_refund',
            'partner_id': self.sale_id.partner_id.id,
            'invoice_date': fields.Date.today(),
            'invoice_date_due': fields.Date.today(),
            'invoice_line_ids': res,
            'sale_order_id': self.sale_id.id,
        })
        self.sale_id.credit_note_ids = [(6, 0, record.ids)]
        return result
