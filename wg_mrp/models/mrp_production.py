from odoo import models, api, fields, _


class MrpProduction(models.Model):
    _inherit = 'mrp.production'

    product_standard_price = fields.Float()

    def _cal_price(self, consumed_moves):
        res = super(MrpProduction, self)._cal_price(consumed_moves)
        finished_move = self.move_finished_ids.filtered(
            lambda x: x.product_id == self.product_id and x.state not in ('done', 'cancel') and x.quantity > 0)
        if finished_move:
            finished_move.ensure_one()
            self.product_standard_price = finished_move.price_unit
        return res

    def _check_product_standard_price(self):
        self.ensure_one()
        mo_cost_threshold = float(self.env['ir.config_parameter'].sudo().get_param(
            'wg_mrp.mo_cost_threshold', 1.5
        ))

        qty = self.product_qty or 1.0
        total_cost = self.extra_cost * qty
        for work_order in self.workorder_ids:
            total_cost += work_order._cal_cost()
        for move in self.move_raw_ids.sudo():
            price_unit = move._get_price_unit()
            total_cost += move.product_uom_qty * price_unit
        current_cost = total_cost / qty if qty else 0

        previous_mo = self.search([('id', '<', self.id), ('product_id', '=', self.product_id.id), ("state", "=", "done")], limit=1, order="id desc")
        previous_cost = previous_mo.product_standard_price
        if previous_cost and current_cost > previous_cost * mo_cost_threshold:
            message = _(
                "The cost for item '%s' from this MO is $%.2f. "
                "It is greater than the previous cost of $%.2f. "
                "Please confirm the components, operations, and quantities."
            ) % (self.product_id.display_name, current_cost, previous_cost)

            return {
                'type': 'ir.actions.act_window',
                'res_model': 'mrp.cost.warning.wizard',
                'view_mode': 'form',
                'context': {
                    'default_production_id': self.id,
                    'default_message': message
                },
                'target': 'new',
            }
        return True

    def pre_button_mark_done(self):
        if not self.env.context.get("skip_cost_check", False):
            for mrp in self:
                cost_check = mrp._check_product_standard_price()
                if cost_check is not True:
                    return cost_check
        return super().pre_button_mark_done()
