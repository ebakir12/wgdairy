from odoo import models, fields, api
from odoo.tools.translate import _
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
    
    @api.model
    def _print_followup_letter(self, partner, options=None):
        _logger.info('Executing _print_followup_letter')
        """Generate the followup letter for the given partner.
        The letter is saved as ir.attachment and linked in the chatter.

        Returns a client action downloading this letter and closing the wizard.
        """
        action = self.env.ref('account_followup.action_report_followup')
        tz_date_str = format_date(self.env, fields.Date.today(), lang_code=self.env.user.lang or get_lang(self.env).code)
        # To avoid having dots in the name of the file.
        tz_date_str = tz_date_str.replace('.', '-')
        followup_letter_name = _("Follow-up %s - %s", partner.display_name, tz_date_str)
        
        # Use _render_qweb_html to generate the report in HTML format
        followup_letter = action.with_context(lang=partner.lang or self.env.user.lang)._render_qweb_html(
            'account_followup.report_followup_print_all', partner.id, data={'options': options or {}}
        )[0]
        
        attachment = self.env['ir.attachment'].create({
            'name': followup_letter_name,
            'raw': followup_letter,
            'res_id': partner.id,
            'res_model': 'res.partner',
            'type': 'binary',
            'mimetype': 'text/html',  # Update the mimetype to 'text/html'
        })
        
        partner.message_post(body=_('Follow-up letter generated'), attachment_ids=[attachment.id])
        
        return {
            'type': 'ir.actions.client',
            'tag': 'close_followup_wizard',
            'params': {
                'url': '/web/content/%s?download=1' % attachment.id,
            }
        }
