from odoo import api, fields, models, exceptions, _


class SaleOrder(models.Model):
    _inherit = "sale.order"

    credit_note_ids = fields.Many2many(
        string="Credit Note",
        comodel_name='account.move',
        copy=False,
    )
    credit_note_count = fields.Integer(
        compute='_compute_credit_note_count',
        string='Credit Note Count',
        copy=False,
    )

    def _compute_credit_note_count(self):
        for rec in self:
            credit_note_ids = rec.sudo().credit_note_ids
            rec.credit_note_count = len(credit_note_ids)

    def action_count_credit_note(self):
        for rec in self:
            domain = [('id', 'in', rec.credit_note_ids.ids)]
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
        picking = self.picking_ids[0]
        return {
                'name': _('Reverse Transfer'),
                'view_mode': 'form',
                'res_model': 'stock.return.picking',
                'type': 'ir.actions.act_window',
                'target': 'new',
                'context': {
                    'default_sale_id': self.id,
                    'default_location_id': picking.location_id.id,
                    'default_picking_id': picking.id,
                }
            }
