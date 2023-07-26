from dateutil.relativedelta import relativedelta
from datetime import date
from odoo import _, api, fields, models
from odoo.exceptions import UserError, ValidationError, Warning


class AccountAnalyticPlan(models.Model):
    _inherit = "account.analytic.plan"

    is_project_job = fields.Boolean(
        default=False,
        readonly=True,
        compute="compute_is_project_job"
    )

    def compute_is_project_job(self):
        for rec in self:
            if rec.name == "PROJECT (JOB)":
                rec.is_project_job = True
            else:
                rec.is_project_job = False

