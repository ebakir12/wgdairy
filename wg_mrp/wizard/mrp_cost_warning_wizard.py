from odoo import models, fields


class MrpCostWarningWizard(models.TransientModel):
    _name = 'mrp.cost.warning.wizard'
    _description = 'MO Cost Warning'

    production_id = fields.Many2one('mrp.production', required=True)
    message = fields.Text(required=True)

    def action_confirm(self):
        return self.production_id.with_context(skip_cost_check=True).button_mark_done()

