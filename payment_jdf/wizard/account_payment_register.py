# -*- coding: utf-8 -*-
# Part of Odoo. See COPYRIGHT & LICENSE files for full copyright and licensing details.

from odoo import api, models, fields, _
from odoo.exceptions import UserError


class AccountPaymentRegister(models.TransientModel):
    _inherit = "account.payment.register"

    # Need to add default get to set the provider and related fields
    @api.model
    def default_get(self, fields):
        res = super(AccountPaymentRegister, self).default_get(fields)
        context = dict(self.env.context or {})
        company = self.env.company
        if context.get('active_id') and context.get('active_model') == 'account.move':
            # Add code for set the value of fields
            invoice_id = self.env['account.move'].sudo().browse(context['active_id'])
            if invoice_id:
                partner = invoice_id.partner_id
                res['mobile'] = partner.phone or partner.mobile or ''
        return res

    provider_id = fields.Many2one('payment.provider', string='Provider', copy=False)
    terminal_id = fields.Char(string='Terminal', readonly=True, copy=False)
    merchant_number = fields.Char(string='Merchant', readonly=True, copy=False)
    payment_jdf = fields.Boolean('Payment via JDF', copy=False)
    # without save card
    is_wo_savecard = fields.Boolean('Direct Payment(Without Save Card)', default=False, copy=False)
    card_number = fields.Char('Card Number', copy=False)
    mobile = fields.Char(string="Mobile Number")
    card_type = fields.Selection([('Farm Plan', 'Farm Plan')], string='Card Type', readonly=True, copy=False)
    cpn = fields.Char('CPN', default="00249", copy=False, help="Credit Plan Number")
    dbc_id = fields.Many2one('payment.jdf.dbc', default=lambda self: self.env.ref('payment_jdf.payment_jdf_dbc_purchase', raise_if_not_found=False), string='DBC', copy=False, help="Descriptive Billing Code")
    save_token = fields.Boolean('Save Payment Details', copy=False, help="Save Payment Details For Later Used")

    @api.onchange('journal_id', 'payment_method_line_id')
    def onchange_journal_payment_method(self):
        if self.journal_id and self.payment_method_line_id and self.payment_method_line_id.journal_id == self.journal_id and self.payment_method_line_id.payment_provider_id:
            self.provider_id = self.payment_method_line_id.payment_provider_id[0].id
            self.terminal_id = self.payment_method_line_id.payment_provider_id[0].terminal_id
            self.merchant_number = self.payment_method_line_id.payment_provider_id[0].merchant_number

    @api.onchange('payment_jdf')
    def onchange_payment_jdf(self):
        context = dict(self.env.context or {})
        if not self.payment_jdf:
            self.payment_token_id = False
            self.card_number = False
            self.cpn = False
            self.dbc_id = False
            self.is_wo_savecard = False
        else:
            if not self.payment_token_id:
                self.is_wo_savecard = True
            self.cpn = '00249'

    @api.onchange('payment_token_id')
    def onchange_payment_token(self):
        if self.payment_token_id and self.payment_token_id.provider_id.code == 'jdf':
            self.card_number = self.payment_token_id.provider_ref
            self.cpn = self.payment_token_id.cpn
            self.dbc_id = self.payment_token_id.dbc_id and self.payment_token_id.dbc_id.id or False
            self.is_wo_savecard = False
        else:
            self.is_wo_savecard = True
            self.card_number = False
            self.cpn = '00249'
            self.dbc_id = ''

    def _create_payment_vals_from_wizard(self, batch_result):
        payment_vals = super(AccountPaymentRegister, self)._create_payment_vals_from_wizard(batch_result=batch_result)
        if self.payment_jdf:
            payment_vals.update({
                'card_type': self.card_type,
                'card_number': self.card_number,
                'provider_id': self.provider_id and self.provider_id.id or False,
                'terminal_id': self.terminal_id,
                'merchant_number': self.merchant_number,
                'payment_jdf': self.payment_jdf,
                'is_wo_savecard': self.is_wo_savecard,
                'save_token': self.save_token,
                'cpn': self.cpn,
                'dbc_id': self.dbc_id and self.dbc_id.id or False,
                'mobile': self.mobile,
            })
            if not self.is_wo_savecard:
                payment_vals.update({'payment_token_id': self.payment_token_id.id, 'save_token': False})
        return payment_vals
