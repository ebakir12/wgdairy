# -*- coding: utf-8 -*-

import io
from collections import OrderedDict

from odoo import models


class IrActionsReport(models.Model):
    _inherit = 'ir.actions.report'

    def _render_qweb_pdf_prepare_streams(self, report_ref, data, res_ids=None):
        """
        At the end of follow up report attach all invoice pdf
        """
        base_streams = super()._render_qweb_pdf_prepare_streams(report_ref, data=data, res_ids=res_ids)

        report = self._get_report(report_ref)
        if report.report_name != "account_followup.report_followup_print_all" or not res_ids:
            return base_streams

        docs = self.env[report.model].browse(res_ids)
        options = data.get('options', {})
        move_ids = self.env["account.move"]
        for doc in docs:
            move_ids |= doc._get_invoices_to_print(options)

        if move_ids:
            pdf_content, _ = self._render_qweb_pdf("account.account_invoices_without_payment", move_ids.ids)
            invoice_pdf_contents = io.BytesIO(pdf_content)
            base_streams[0] = {"stream": invoice_pdf_contents, 'attachment': None}
        return base_streams
