from odoo import api, fields, models, exceptions, _


class SaleOrder(models.Model):
    _inherit = "sale.order"

    account_move_ids = fields.Many2many(
        string="Credit Note",
        comodel_name='account.move',
        copy=False,
    )
    credit_note_count = fields.Integer(
        compute='_compute_credit_note_count',
        string='Credit Note Count',
        copy=False,
    )
    is_srvice = fields.Boolean(
        default=False,
        compute='compute_is_srvice',
    )

    def compute_is_srvice(self):
        type_list = []
        for rec in self:
            for line in rec.order_line:
                type_list.append(line.product_template_id.detailed_type)
            for t_list in type_list:
                if t_list != 'service':
                    rec.is_srvice = True
            if not rec.is_srvice:
                rec.is_srvice = False

    def _compute_credit_note_count(self):
        for rec in self:
            account_move_ids = rec.sudo().account_move_ids
            rec.credit_note_count = len(account_move_ids)

    def action_count_credit_note(self):
        for rec in self:
            domain = [('id', 'in', rec.account_move_ids.ids)]
            view_tree = {
                'name': _(' Credit Notes'),
                'view_type': 'form',
                'view_mode': 'tree,form',
                'res_model': 'account.move',
                'type': 'ir.actions.act_window',
                'domain': domain,
            }
            return view_tree

    def action_return_and_credit_note(self):
        stock_picking = self.picking_ids[0]
        return {
                'name': _('Reverse Transfer'),
                'view_mode': 'form',
                'res_model': 'stock.return.picking',
                'type': 'ir.actions.act_window',
                'target': 'new',
                'context': {
                    'default_sale_id': self.id,
                    'default_location_id': stock_picking.location_id.id,
                    'default_picking_id': stock_picking.id,
                }
            }
