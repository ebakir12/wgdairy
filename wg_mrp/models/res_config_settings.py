from odoo import models, fields


class ResConfigSettings(models.TransientModel):
    _inherit = 'res.config.settings'

    mo_cost_threshold = fields.Float(string="MO Cost Threshold Multiplier", default=1.5, config_parameter='wg_mrp.mo_cost_threshold')
