from odoo import models, fields, api, _
from odoo.tools.misc import format_date, get_lang

import logging
_logger = logging.getLogger(__name__)


class AccountFollowupReport(models.AbstractModel):
    _inherit = 'account.followup.report'

    def _get_followup_report_html_render_values(self, options):
        res = super(AccountFollowupReport, self)._get_followup_report_html_render_values(options)
        res['report_summary'] = ""
        res['report_title'] = "Statement"
        return res
    
    def _get_followup_report_columns_name(self):
        columns = super()._get_followup_report_columns_name()
        for column in columns:
            if column["name"] == _("Total Due"):
                column["style"] = column["style"] + " min-width: 140px;" 
        return columns