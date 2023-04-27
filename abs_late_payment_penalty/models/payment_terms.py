
from odoo import api,fields,models,_
import odoo.addons.decimal_precision as dp
from datetime import date

class AccountPaymentTerm(models.Model):
    _inherit = "account.payment.term"

    penalty_type_id = fields.Many2one('penalty.type',string='Penalty Type')


