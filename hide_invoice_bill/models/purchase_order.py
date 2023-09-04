from odoo import models, fields, api, _
from datetime import date, datetime
from dateutil.relativedelta import relativedelta
import re
from odoo.exceptions import ValidationError


class PurchaseOrder(models.Model):
    _inherit = 'purchase.order'

    is_group_no_create_bill = fields.Boolean(compute='compute_has_group_no_create_bill')
    def compute_has_group_no_create_bill(self):
        for rec in self:
            if self.env.user.has_group('hide_invoice_bill.group_no_create_bill'):
                rec.is_group_no_create_bill = True
            else:
                rec.is_group_no_create_bill = False


