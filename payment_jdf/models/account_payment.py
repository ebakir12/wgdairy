# -*- coding: utf-8 -*-
# Part of Odoo. See COPYRIGHT & LICENSE files for full copyright and licensing details.

import logging

from lxml import etree, html

from datetime import datetime
import xmltodict
import requests
import json
# import collections
from collections.abc import Iterable, Mapping

from odoo import api, fields, models, _
from odoo.exceptions import ValidationError, UserError

_logger = logging.getLogger(__name__)


def dict_convert(data):
    if isinstance(data, str):
        b = str(data)
        if 'soapenv:' in b or '@xmlns:' in b or 'ax29:' in b or 'ax211:' in b or \
            '@xmlns:' in b or 'ns:' in b or '@xsi:' in b or \
            'ax27:' in b or 'ax25:' in b or 'ax23:' in b or 'ax21:' in b or 'ax22:' in b or 'ax28:' in b or 'ax26:' in b:
            b = b.replace("soapenv:", "").replace('ax211:', "").replace("@xmlns:", "").replace("ax29:", "").replace("ns:", "").replace("@xsi:", "").replace("ax27:", "").replace("ax25:", "").replace("ax21:", "").replace("ax23:", "").replace("ax22:", "").replace("ax28:", "").replace("ax26:", "")
        return b
    elif isinstance(data, Mapping):
        c = dict(map(dict_convert, data.items()))
        for k in c.keys():
            if '@xsi:' in k:
                c[k.split(':')[1]] = c.pop(k)
        return c
    elif isinstance(data, Iterable):
        v = type(data)(map(dict_convert, data))
        return v
    else:
        return data


class AccountPayment(models.Model):
    _inherit = "account.payment"

    provider_id = fields.Many2one('payment.provider', string='Provider', copy=False)
    terminal_id = fields.Char(string='Terminal', readonly=True, copy=False)
    merchant_number = fields.Char(string='Merchant', readonly=True, copy=False)
    payment_jdf = fields.Boolean('Payment via JDF', copy=False)
    # without save card
    is_wo_savecard = fields.Boolean('Direct Payment(Without Save Card)', default=False, copy=False)
    card_number = fields.Char('Card Number', copy=False)
    card_type = fields.Selection([('Farm Plan', 'Farm Plan')], string='Card Type', readonly=True, copy=False)
    mobile = fields.Char(string="Mobile Number")
    cpn = fields.Char('CPN', copy=False, help="Credit Plan Number")
    authorization_number = fields.Char('Authorization Number', copy=False, help="Authorization Number")
    dbc_id = fields.Many2one('payment.jdf.dbc', default=lambda self: self.env.ref('payment_jdf.payment_jdf_dbc_payment', raise_if_not_found=False), string='DBC', copy=False, help="Descriptive Billing Code")
    save_token = fields.Boolean('Save Payment Details', copy=False, help="Save Payment Details For Later Used")

    @api.model_create_multi
    def create(self, vals_list):
        res_ids = super(AccountPayment, self).create(vals_list)
        for rec in res_ids:
            if rec.payment_token_id and rec.payment_token_id.provider_code == 'jdf':
                rec.card_number = rec.payment_token_id.provider_ref
                rec.cpn = rec.payment_token_id.cpn
                rec.dbc_id = rec.payment_token_id.dbc_id and rec.payment_token_id.dbc_id.id or False
        return res_ids

    def write(self, vals):
        if vals.get('payment_token_id'):
            token_id = self.env['payment.token'].sudo().browse(vals['payment_token_id'])
            if token_id and token_id.provider_code == 'jdf':
                vals.update({
                    'card_number': token_id.provider_ref,
                    'cpn': token_id.cpn,
                    'dbc_id': token_id.dbc_id and token_id.dbc_id.id or False,
                })
        res = super(AccountPayment, self).write(vals)
        return res

    @api.onchange('payment_method_code')
    def onchange_payment_method_code(self):
        context = dict(self.env.context or {})
        if self.payment_method_code != 'jdf':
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
            self.mobile = self.partner_id.mobile or self.partner_id.phone or ''
        else:
            self.is_wo_savecard = True
            self.card_number = False
            self.cpn = '00249'
            self.dbc_id = ''

    def _create_transaction(self, trans_id, invoice_id=False, provider=False):
        _logger.info('_create_transaction')
        _logger.info(self)
        _logger.info(self.payment_method_id.id)
        _logger.info(trans_id)
        provider_id = provider if provider else self.provider_id
        # orders = invoice_id.line_ids.sale_line_ids.order_id
        values = {
            'partner_id': self.partner_id.id,
            # TODO: needs to be grabbed dynamically
            'payment_method_id': 167,
            'provider_id': provider_id and provider_id.id,
            'provider_reference': str(trans_id),
            'amount': self.amount,
            'currency_id': self.currency_id.id,
            # 'sale_order_ids': [(6, 0, orders.ids)],
            'company_id': provider_id and provider_id.company_id and provider_id.company_id.id,
            'operation': 'online_direct'
        }
        if invoice_id:
            values.update({'invoice_ids': [(6, 0, [invoice_id.id])],})
        transaction_id = self.env['payment.transaction'].create(values)
        _logger.info('_create_transaction transaction_id %s', transaction_id)
        return transaction_id

    def action_post(self):
        ''' Add code for post payment with jdf payment. '''
        context = dict(self.env.context or {})
        self.env.context = context
        payments_need_tx = self.filtered(
            lambda p: (p.payment_token_id and p.payment_jdf) or \
                (p.payment_jdf and p.payment_method_code == 'jdf')
        )
        if context.get('is_jdf_register_pay') and payments_need_tx:
            payments_need_tx.sudo().post_payment_jdf()
            payments_trans_done = self.filtered(lambda pay: pay.payment_transaction_id and pay.payment_transaction_id.state == 'done')
            return super(AccountPayment, payments_trans_done).action_post()
        else:
            payments_need_tx = self.filtered(
                    lambda p: ((p.payment_token_id and p.payment_token_id.provider_id.code == 'jdf') or \
                        (p.payment_method_code == 'jdf' and p.card_number and p.cpn and p.dbc_id)) \
                         and p.payment_type != 'outbound' and not p.authorization_number
                        )
            if payments_need_tx:
                payments_need_tx.sudo().with_context({'manual_payment': True}).post_payment_jdf()
                payments_trans_done = self.filtered(lambda pay: pay.payment_transaction_id and pay.payment_transaction_id.state == 'done')
                return super(AccountPayment, payments_trans_done).action_post()
        action_post = super(AccountPayment, self).action_post()
        _logger.info(action_post)
        return action_post

    def _prepare_payment_transaction_vals(self, **extra_create_values):
        _logger.info('_prepare_payment_transaction_vals')
        super()._prepare_payment_transaction_vals(**extra_create_values)
        self.ensure_one()
        transaction_ref = self.env['payment.transaction'].search([('reference', '=', self.ref)])
        provider_code = self.payment_token_id and self.payment_token_id.provider_id.code or self.provider_id.code or 'jdf'
        new_ref = transaction_ref._compute_reference(provider_code=provider_code, prefix=self.ref)

        vals = {
            'provider_id': self.payment_token_id.provider_id.id,
            'reference': self.ref if not transaction_ref else new_ref,
            'amount': self.amount,
            'currency_id': self.currency_id.id,
            'partner_id': self.partner_id.id,
            'token_id': self.payment_token_id.id,
            'operation': 'offline',
            'payment_id': self.id,
            **extra_create_values,
        }
        return vals

    def post_payment_jdf(self):
        """Customer Register Payment"""
        context = dict(self.env.context or {})
        payment_token = self.env['payment.token']
        _logger.info(context)
        if context.get('active_id') and context.get('active_model') == 'account.move':
            _logger.info('active_id and active_model == account.move')
            for rec in self:
                _logger.info('INSIDE FOR rec in self')
                _logger.info(rec)
                invoice_id = self.env['account.move'].browse(context['active_id'])
                response = {}
                # Credit Authorize Invoice Payment
                if rec.provider_id and invoice_id and \
                        invoice_id.move_type in ['out_invoice', 'in_invoice']:
                    headers = {'Content-Type': 'text/xml'}
                    url = rec.provider_id.request_url
                    card_number = rec.card_number
                    cpn = rec.cpn
                    dbc = rec.dbc_id.name
                    invoice_id.partner_id.phone = rec.mobile or ''
                    if not rec.is_wo_savecard and rec.payment_token_id:
                        card_number = rec.payment_token_id.provider_ref
                        cpn = rec.payment_token_id.cpn
                        dbc = rec.payment_token_id.dbc_id.name
                    journal_id = rec.journal_id or rec.provider_id and rec.provider_id.journal_id or False
                    if not rec.provider_id or not journal_id:
                        raise ValidationError(_("Please configure your John Deere Financial provider with account journal."))

                    # Convert Currency Amount
                    from_currency_id = rec.currency_id or rec.company_id.currency_id
                    to_currency_id = rec.provider_id.journal_id.currency_id or rec.provider_id.journal_id.company_id.currency_id
                    currency_amount = rec.amount
                    if from_currency_id and to_currency_id and from_currency_id != to_currency_id:
                        currency_amount = from_currency_id._convert(rec.amount, to_currency_id, rec.provider_id.journal_id.company_id, fields.Date.today())

                    # currency_amount = rec.amount
                    if not invoice_id.name and invoice_id.invoice_line_ids:
                        raise ValidationError(_("Require fields:: Invoice Number or product of Invoice"))
                    activity = 'Purchase'
                    if rec.provider_id and rec.provider_id.capture_manually:
                        activity = 'Authorization'

                    _logger.info('activity %s', activity)

                    try:
                        _logger.info('authorization')
                        # Written code for make a JDF payment request
                        data = """<?xml version="1.0" encoding="UTF-8"?>
                                <SOAP-ENV:Envelope xmlns:SOAP-ENV="http://schemas.xmlsoap.org/soap/envelope/">
                                    <SOAP-ENV:Header>
                                        <Service>PointOfSale</Service>
                                        <Activity>%s</Activity>
                                        <SourceSystem>Connect2</SourceSystem>
                                        <SourceID>1000</SourceID>
                                        <ISFmsgVersion>2.0</ISFmsgVersion>
                                        <ActivityMsgVersion>1.0</ActivityMsgVersion>
                                        <Locale>en_US</Locale>
                                        <TimeStamp/>
                                    </SOAP-ENV:Header>
                                    <SOAP-ENV:Body>
                                        <POS:PointOfSale xmlns:POS="http://pos.jdc.deere.com/xml" POS:version="" POS:vendor="">
                                            <POS:amount>%s</POS:amount>
                                            <POS:saleDate>%s</POS:saleDate>
                                            <POS:productLine>Farm Plan</POS:productLine>
                                            <POS:merchant>
                                                <POS:terminalNumber>%s</POS:terminalNumber>
                                                <POS:merchantNumber>%s</POS:merchantNumber>
                                                <POS:invoiceNumber>%s</POS:invoiceNumber>
                                                <POS:purchaseOrderNumber/>
                                            </POS:merchant>
                                            <POS:customer>
                                                <POS:card>
                                                    <POS:cardNumber>%s</POS:cardNumber>
                                                    <POS:cardType>Farm Plan</POS:cardType>
                                                </POS:card>
                                            <POS:patronNumber/>
                                            </POS:customer>
                                            <POS:creditPlan>
                                                <POS:creditPlanNumber>%s</POS:creditPlanNumber>
                                                <POS:descriptiveBillingCode>%s</POS:descriptiveBillingCode>
                                                <POS:serialNumber/>
                                                <POS:modelNumber/>
                                            </POS:creditPlan>
                                        </POS:PointOfSale>
                                    </SOAP-ENV:Body>
                                </SOAP-ENV:Envelope>""" % (activity, currency_amount, fields.datetime.now().strftime('%Y-%m-%dT%H:%M:%S'), rec.provider_id.terminal_id, rec.provider_id.merchant_number, rec.name, card_number, cpn, rec.dbc_id.name)
                        request = requests.post(url=url, data=data, headers=headers)
                        str_dict = json.dumps(xmltodict.parse(request.content))
                        json_data = json.loads(str_dict)
                        dict_response = dict_convert(json_data)
                        response_body = dict_response['SOAP-ENV:Envelope']['SOAP-ENV:Body']
                        if request.status_code == 200:
                            _logger.info('status_code 200 authorization')
                            if 'POS:PointOfSale' in response_body:
                                response_text = response_body['POS:PointOfSale']['POS:statusMessage']
                                trans_id = response_body['POS:PointOfSale']['POS:Id']
                                transaction_id = rec._create_transaction(trans_id=trans_id, invoice_id=invoice_id, provider=rec.provider_id)
                                if response_body['POS:PointOfSale']['POS:statusCode'] == 'Approved':
                                    if rec.save_token:
                                        token_id = payment_token.create({'payment_details': rec.card_number,
                                                                        'provider_id': rec.provider_id.id,
                                                                        'partner_id': rec.partner_id.id,
                                                                        'provider_ref': rec.card_number,
                                                                        'cpn': rec.cpn,
                                                                        'dbc_id': rec.dbc_id.id
                                                                        })
                                        rec.payment_token_id = token_id.id
                                    if activity == 'Authorization':
                                        rec.authorization_number = response_body['POS:PointOfSale']['POS:authorizationResponse']['POS:authorization']['POS:authorizationNumber']
                                        transaction_id._set_authorized(state_message=response_text)
                                    else:
                                        transaction_id._set_done(state_message=response_text)
                                    if not rec.is_wo_savecard or rec.save_token:
                                        transaction_id.token_id = rec.payment_token_id and rec.payment_token_id.id or False
                                    invoice_id.write({'transaction_ids': [(4, transaction_id.id)]})
                                    rec.update({
                                        'payment_transaction_id': transaction_id.id,
                                        'company_id': rec.company_id.id,
                                    })
                                    transaction_id.write({
                                        'payment_id': rec.id,
                                        'is_post_processed': True
                                    })
                                else:
                                    _logger.info(response_text)
                                    transaction_id._set_error(state_message=response_text)
                            else:
                                _logger.info(response_body)
                                raise UserError(_("John Deere Financial Error! : %s !" % dict_response))
                        else:
                            raise UserError(_("John Deere Financial Error! : %s !" % dict_response))

                    except UserError as e:
                        raise UserError(_(e.args[0]))
                    except ValidationError as e:
                        raise ValidationError(e.args[0])
                    except Exception as e:
                        raise UserError(_("John Deere Financial Error! : %s !" % e))
                # rec.update({
                #     # 'card_number': '',
                #     'card_type': '',
                # })
        else:
            _logger.info('manual_payment')
            for rec in self:
                headers = {'Content-Type': 'text/xml'}

                if rec.mobile and rec.partner_id:
                    rec.partner_id.mobile = rec.mobile

                journal_id = rec.journal_id or rec.provider_id and rec.provider_id.journal_id or False

                provider_id = rec.payment_token_id.provider_id
                if not provider_id:
                    provider_id = self.env['payment.provider'].sudo().search([('code', '=', 'jdf')], limit=1)

                if not provider_id or not journal_id:
                    raise ValidationError(_("Please configure your John Deere Financial provider with account journal."))

                url = provider_id.request_url
                card_number = rec.payment_token_id.provider_ref if rec.payment_token_id else rec.card_number
                cpn = rec.payment_token_id.cpn if rec.payment_token_id else rec.cpn
                dbc_id = rec.payment_token_id.dbc_id if rec.payment_token_id else rec.dbc_id

                # Convert Currency Amount
                from_currency_id = rec.currency_id or rec.company_id.currency_id
                to_currency_id = provider_id.journal_id.currency_id or provider_id.journal_id.company_id.currency_id
                currency_amount = rec.amount
                if from_currency_id and to_currency_id and from_currency_id != to_currency_id:
                    currency_amount = from_currency_id._convert(rec.amount, to_currency_id, provider_id.journal_id.company_id, fields.Date.today())

                # currency_amount = rec.amount
                # if not invoice_id.name and invoice_id.invoice_line_ids:
                #     raise ValidationError(_("Require fields:: Invoice Number or product of Invoice"))
                name = self.env['ir.sequence'].next_by_code('account.payment.jdf')
                # # rec.name = name
                activity = 'Payment'
                try:
                    _logger.info('try payment')
                    # Written code for make a JDF payment request
                    data = """<?xml version="1.0" encoding="UTF-8"?>
                            <SOAP-ENV:Envelope xmlns:SOAP-ENV="http://schemas.xmlsoap.org/soap/envelope/">
                                <SOAP-ENV:Header>
                                    <Service>PointOfSale</Service>
                                    <Activity>%s</Activity>
                                    <SourceSystem>Connect2</SourceSystem>
                                    <SourceID>1000</SourceID>
                                    <ISFmsgVersion>2.0</ISFmsgVersion>
                                    <ActivityMsgVersion>2.0</ActivityMsgVersion>
                                    <Locale>en_US</Locale>
                                    <TimeStamp/>
                                </SOAP-ENV:Header>
                                <SOAP-ENV:Body>
                                    <POS:PointOfSale xmlns:POS="http://pos.jdc.deere.com/xml" POS:version="" POS:vendor="">
                                        <POS:amount>%s</POS:amount>
                                        <POS:cashAmount>%s</POS:cashAmount>
                                        <POS:saleDate>%s</POS:saleDate>
                                        <POS:productLine>Farm Plan</POS:productLine>
                                        <POS:merchant>
                                            <POS:terminalNumber>%s</POS:terminalNumber>
                                            <POS:merchantNumber>%s</POS:merchantNumber>
                                            <POS:invoiceNumber>%s</POS:invoiceNumber>
                                            <POS:purchaseOrderNumber/>
                                        </POS:merchant>
                                        <POS:customer>
                                            <POS:card>
                                                <POS:cardNumber>%s</POS:cardNumber>
                                                <POS:cardType>Farm Plan</POS:cardType>
                                            </POS:card>
                                        <POS:patronNumber/>
                                        <POS:checkNumber/>
                                        </POS:customer>
                                        <POS:creditPlan>
                                            <POS:creditPlanNumber>%s</POS:creditPlanNumber>
                                            <POS:descriptiveBillingCode>%s</POS:descriptiveBillingCode>
                                            <POS:serialNumber/>
                                            <POS:modelNumber/>
                                        </POS:creditPlan>
                                    </POS:PointOfSale>
                                </SOAP-ENV:Body>
                            </SOAP-ENV:Envelope>""" % (activity, currency_amount, currency_amount, fields.datetime.now().strftime('%Y-%m-%dT%H:%M:%S'), provider_id.terminal_id, provider_id.merchant_number, name, card_number, cpn, dbc_id.name)
                    _logger.info('data')
                    _logger.warning(data)
                    request = requests.post(url=url, data=data, headers=headers)
                    _logger.warning(request)
                    str_dict = json.dumps(xmltodict.parse(request.content))
                    _logger.warning(str_dict)
                    json_data = json.loads(str_dict)
                    _logger.warning(json_data)
                    dict_response = dict_convert(json_data)
                    _logger.warning(dict_response)
                    response_body = dict_response['SOAP-ENV:Envelope']['SOAP-ENV:Body']
                    _logger.info('response_body')
                    _logger.warning(response_body)
                    if request.status_code == 200:
                        _logger.info('status_code 200')
                        if 'POS:PointOfSale' in response_body:
                            _logger.info('POS:PointOfSale')
                            response_text = response_body['POS:PointOfSale']['POS:statusMessage']
                            trans_id = response_body['POS:PointOfSale']['POS:Id']
                            transaction_id = rec._create_transaction(trans_id=trans_id, invoice_id=False, provider=provider_id)
                            if response_body['POS:PointOfSale']['POS:statusCode'] == 'RECEIVED':
                                _logger.info('RECEIVED')
                                if rec.save_token:
                                    _logger.info('save_token')
                                    token_id = payment_token.create({
                                                    'payment_details': rec.card_number,
                                                    'provider_id': provider_id.id,
                                                    'partner_id': rec.partner_id.id,
                                                    'provider_ref': rec.card_number,
                                                    'cpn': rec.cpn,
                                                    'dbc_id': rec.dbc_id.id
                                                })
                                    transaction_id.token_id = token_id.id
                                # RECEIVED
                                transaction_id._set_done(state_message=response_text)
                                rec.update({
                                    'payment_transaction_id': transaction_id.id,
                                    'company_id': rec.company_id.id,
                                })
                                transaction_id.write({
                                    'payment_id': rec.id,
                                    'is_post_processed': True
                                })
                            else:
                                _logger.info('else response text')
                                _logger.info(response_text)
                                transaction_id._set_error(state_message=response_text)
                        else:
                            _logger.info('else response_body')
                            _logger.info(response_body)
                            raise UserError(_("John Deere Financial Error! : %s !" % dict_response))
                    else:
                        _logger.info('raise UserError John Deere')
                        raise UserError(_("John Deere Financial Error! : %s !" % dict_response))

                except UserError as e:
                    raise UserError(_(e.args[0]))
                except ValidationError as e:
                    raise ValidationError(e.args[0])
                except Exception as e:
                    raise UserError(_("John Deere Financial Error! : %s !" % e))
            # rec.update({
            #     # 'card_number': '',
            #     'card_type': '',})
        return True
