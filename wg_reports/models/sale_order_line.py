# -*- coding: utf-8 -*-

from odoo import models, fields, api, _


class SaleOrderLine(models.Model):
    _inherit = 'sale.order.line'

    order_date_order = fields.Datetime(related='order_id.date_order', store=True)
    product_categ_id = fields.Many2one(related='product_id.categ_id', store=True)
    qty_to_delivered = fields.Float(
        string="Quantity To Deliver",
        compute='_compute_qty_to_delivered',
        digits='Product Unit of Measure',
        store=True)
    expected_invoice_amount = fields.Monetary(
        compute='_compute_expected_invoice_amount',
        store=True
    )
    delivery_status = fields.Selection(related="order_id.delivery_status", store=True)

    @api.depends('qty_delivered', 'qty_invoiced', 'product_uom_qty', 'state')
    def _compute_qty_to_delivered(self):
        for line in self:
            line.qty_to_delivered = line.product_uom_qty - line.qty_delivered

    @api.depends('price_unit', 'qty_invoiced', 'product_uom_qty', 'state')
    def _compute_expected_invoice_amount(self):
        for line in self:
            line.expected_invoice_amount = (line.product_uom_qty - line.qty_invoiced) * line.price_unit
