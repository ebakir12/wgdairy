from odoo import api, fields, models


class ResPartner(models.Model):
    _inherit = 'res.partner'
    is_customer = fields.Boolean("Is Customer", default=False)
    customer_id = fields.Many2one('res.partner', string="Customer")
    is_vendor = fields.Boolean("Is Vendor", default=False)
    vendor_id = fields.Many2one('res.partner', string="Vendor")
