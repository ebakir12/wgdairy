# -*- coding: utf-8 -*-

from odoo import models, fields, api, _
from odoo.addons.sale.models.sale_order import SaleOrder


@api.depends('partner_id')
def _compute_partner_shipping_id(self):
    for order in self:
        if order.partner_id:
            shipping_addresses = order.partner_id._get_possible_delivery_addresses()
            if len(shipping_addresses) > 1:
                order.partner_shipping_id = False
                continue
            order.partner_shipping_id = order.partner_id.address_get(['delivery'])['delivery'] if order.partner_id else False

SaleOrder._compute_partner_shipping_id = _compute_partner_shipping_id
