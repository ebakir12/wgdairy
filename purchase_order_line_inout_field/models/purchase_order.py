from odoo import fields, models, api, _
from datetime import datetime


class PurchaseOrderLine(models.Model):
    _inherit = 'purchase.order.line'

    in_out_moves = fields.Char(
        string='In / out',
        compute='_compute_in_out_moves'
    )
    onhand_forcast_quantities = fields.Char(
        string='Onhand / Forcasted',
        compute='_compute_onhand_forcast_quantities'
    )

    @api.depends('product_id.nbr_moves_in', 'product_id.nbr_moves_out')
    def _compute_in_out_moves(self):
        for record in self:
            record.in_out_moves = str(record.product_id.nbr_moves_in) + ' / ' + str(record.product_id.nbr_moves_out)

    @api.depends('product_id.qty_available', 'product_id.virtual_available')
    def _compute_onhand_forcast_quantities(self):
        for record in self:
            record.onhand_forcast_quantities = str(record.product_id.qty_available) + ' / ' + str(record.product_id.virtual_available)