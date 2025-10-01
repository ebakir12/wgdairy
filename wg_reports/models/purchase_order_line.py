# -*- coding: utf-8 -*-

from odoo import models, fields, api, _


class PurchaseOrderLine(models.Model):
    _inherit = 'purchase.order.line'

    product_categ_id = fields.Many2one(related='product_id.categ_id', store=True)
    qty_to_received = fields.Float(
        string="Quantity To Receive",
        compute='_compute_qty_to_received',
        digits='Product Unit of Measure',
        store=True)
    expected_bills_amount = fields.Monetary(
        compute='_compute_expected_bills_amount',
        store=True
    )
    receipt_status = fields.Selection(related="order_id.receipt_status", store=True)
    invoice_status = fields.Selection(related="order_id.invoice_status", store=True)
    date_order = fields.Datetime(store=True)

    @api.depends('qty_received', 'qty_invoiced', 'product_uom_qty', 'state')
    def _compute_qty_to_received(self):
        for line in self:
            line.qty_to_received = line.product_uom_qty - line.qty_received

    @api.depends('price_unit', 'qty_invoiced', 'product_uom_qty', 'state')
    def _compute_expected_bills_amount(self):
        for line in self:
            line.expected_bills_amount = (line.product_uom_qty - line.qty_invoiced) * line.price_unit
