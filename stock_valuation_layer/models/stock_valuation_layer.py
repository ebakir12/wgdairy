# -*- coding: utf-8 -*-

from odoo import models, fields, api, _

class StockValuationLayer(models.Model):
    _inherit = 'stock.valuation.layer'

    unit_cost = fields.Monetary('Unit Value', readonly=False)
    value = fields.Monetary('Total Value', readonly=False)