from odoo import api, fields, models, exceptions, _


class AccountMove(models.Model):
    _inherit = "account.move"

    sale_order_id = fields.Many2one(
        string="Sale Order",
        comodel_name='sale.order',
    )
    account_move_count = fields.Integer(
        compute='_compute_account_move_count',
        string='Account Move Count',
    )

    def _compute_account_move_count(self):
        for rec in self:
            sale_order_id = rec.sudo().sale_order_id
            rec.account_move_count = len(sale_order_id)

    def action_count_account_move(self):
        for rec in self:
            domain = [('id', '=', rec.sale_order_id.id)]
            view_tree = {
                'name': _('Sale Order'),
                'view_type': 'form',
                'view_mode': 'tree,form',
                'res_model': 'sale.order',
                'type': 'ir.actions.act_window',
                'domain': domain,
            }
            return view_tree
