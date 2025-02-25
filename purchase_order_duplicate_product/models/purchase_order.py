from odoo import fields, models, api, _
from odoo.exceptions import ValidationError


class PurchaseOrder(models.Model):
    _inherit = 'purchase.order'
    _description = 'Purchase Order'

    @api.onchange('order_line')
    def _check_exist_product_in_line(self):
        for purchase in self:
            exist_product_list = []
            for line in purchase.order_line:
                if line.product_id.id in exist_product_list:
                    # Skip validation for note or section lines.
                    if line.display_type in ('line_section', 'line_note'):
                        continue
                    raise ValidationError(_('Product should be unique per line.'))
                exist_product_list.append(line.product_id.id)


