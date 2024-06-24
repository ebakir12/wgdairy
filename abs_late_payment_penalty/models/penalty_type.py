from odoo import api, fields, models, _
import odoo.addons.decimal_precision as dp
from datetime import date


class PenaltyType(models.Model):
    _name = "penalty.type"
    _rec_name = 'name'

    name = fields.Char('Penalty Name', required=True)
    penalty_parent = fields.Many2one('penalty.type', "Penalty Parent",
                                     domain="[('parent','=',True),('id','!=',id)]")
    fixed_amount = fields.Float("Penalty Amount", default=0.0, required=True)
    percentage_of_penalty = fields.Float("Penalty Percentage", digits='Account', default=0.0)
    min_percentage_penalty = fields.Float("Minimum Penalty Amount", default=0.0)
    parent = fields.Boolean('Parent')
    penalty = fields.Selection([('fixed', 'Penalty Amount'),
                                ('penalty_percentage', 'Penalty Percentage')
                                   , ], string='Penalty Type', required=True)
