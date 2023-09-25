from dateutil.relativedelta import relativedelta
from datetime import date
from odoo import _, api, fields, models
from odoo.exceptions import UserError, ValidationError, Warning


class AccountMoveLine(models.Model):
    _inherit = "account.move.line"

    blocked = fields.Boolean(
        string='No Follow-up',
        default=False,
        help="You can check this box to mark this journal item as a litigation with the "
             "associated partner",
        compute='_compute_blocked',
    )

    @api.depends('move_id.invoice_line_ids')
    def _compute_blocked(self):
        for rec in self:
            if rec.move_id.invoice_line_ids:
                total_plan = []
                for line in rec.move_id.invoice_line_ids:
                    if line.analytic_distribution:
                        for analytic, percentage in line.analytic_distribution.items():
                            analytic_distribution_types = []
                            analytic_distribution_type = line.env['account.analytic.account'].browse(
                                int(analytic)).plan_id
                            analytic_distribution_types.append(analytic_distribution_type.is_project_job)
                            if True in analytic_distribution_types:
                                total_plan.append(True)
                if True in total_plan:
                    rec.blocked = True
                else:
                    rec.blocked = False
            else:
                rec.blocked = False
