
from odoo import api, fields, models


class SaleOrderLine(models.Model):
    _inherit = 'sale.order.line'

    replenish_check = fields.Boolean()
    replenish_quantity = fields.Float()