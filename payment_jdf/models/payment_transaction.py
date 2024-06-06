# -*- coding: utf-8 -*-
# Part of Odoo. See COPYRIGHT & LICENSE files for full copyright and licensing details.

from odoo import fields, models, _
import requests
import json
from odoo.addons.payment_jdf.models.account_payment import dict_convert
import xmltodict
from odoo.exceptions import UserError
import logging

_logger = logging.getLogger(__name__)


class PaymentTransaction(models.Model):
    _inherit = 'payment.transaction'

    def _send_capture_request(self, amount_to_capture=None):
        _logger.warning('_send_capture_request')
        _logger.warning('amount_to_capture %s', amount_to_capture)
        _logger.warning('self reference %s', self.reference)
        _logger.warning(self)
        super()._send_capture_request(amount_to_capture=amount_to_capture)
        if self.provider_code != 'jdf':
            return
        headers = {'Content-Type': 'text/xml'}
        url = self.provider_id.request_url
        card_number = self.payment_id.card_number
        cpn = self.payment_id.cpn
        dbc = self.payment_id.dbc_id.name
        from_currency_id = self.currency_id or self.company_id.currency_id
        to_currency_id = self.provider_id.journal_id.currency_id or self.provider_id.journal_id.company_id.currency_id
        currency_amount = self.amount
        if from_currency_id and to_currency_id and from_currency_id != to_currency_id:
            currency_amount = from_currency_id._convert(self.amount, to_currency_id, self.provider_id.journal_id.company_id, fields.Date.today())
        
        activity = 'Capture'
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
                        <POS:authorization>
                            <POS:authorizationNumber>%s</POS:authorizationNumber>
                        </POS:authorization>
                    </POS:PointOfSale>
                </SOAP-ENV:Body>
            </SOAP-ENV:Envelope>""" % (activity, currency_amount, fields.datetime.now().strftime('%Y-%m-%dT%H:%M:%S'), self.provider_id.terminal_id, self.provider_id.merchant_number, 'INV/2024/0004606', card_number, cpn, dbc, self.payment_id.authorization_number)
        request = requests.post(url=url, data=data, headers=headers)
        str_dict = json.dumps(xmltodict.parse(request.content))
        json_data = json.loads(str_dict)
        dict_response = dict_convert(json_data)
        response_body = dict_response['SOAP-ENV:Envelope']['SOAP-ENV:Body']
        if request.status_code == 200:
            if 'POS:PointOfSale' in response_body:
                response_text = response_body['POS:PointOfSale']['POS:statusMessage']
                trans_id = response_body['POS:PointOfSale']['POS:Id']
                if response_body['POS:PointOfSale']['POS:statusCode'] == 'Approved':
                    self._set_done(state_message=response_text)
                    if not self.payment_id: self._cron_finalize_post_processing()
                    if self.payment_id and self.payment_id.state == 'draft' and self.state == 'done':
                        self.payment_id.action_post()
                        (self.payment_id.line_ids + self.invoice_ids.line_ids).filtered(
                            lambda line: line.account_id == self.payment_id.destination_account_id
                            and not line.reconciled
                        ).reconcile()
                        self.is_post_processed = True
                else:
                    _logger.info(response_text)
                    self._set_error(state_message=response_text)
            else:
                _logger.info(response_body)
                self._set_error(state_message=response_body)
        else:
            raise UserError(_("John Deere Financial Error! : %s !" % dict_response))

    def _send_void_request(self, amount_to_capture=None):
        _logger.warning('_send_void_request')
        super()._send_capture_request(amount_to_capture=amount_to_capture)
        if self.provider_code != 'jdf':
            return
        headers = {'Content-Type': 'text/xml'}
        url = self.provider_id.request_url
        card_number = self.payment_id.card_number
        cpn = self.payment_id.cpn
        dbc = self.payment_id.dbc_id.name
        from_currency_id = self.currency_id or self.company_id.currency_id
        to_currency_id = self.provider_id.journal_id.currency_id or self.provider_id.journal_id.company_id.currency_id
        currency_amount = self.amount
        if from_currency_id and to_currency_id and from_currency_id != to_currency_id:
            currency_amount = from_currency_id._convert(self.amount, to_currency_id, self.provider_id.journal_id.company_id, fields.Date.today())
        activity = 'CancelAuthorization'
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
                        <POS:authorization>
                            <POS:authorizationNumber>%s</POS:authorizationNumber>
                        </POS:authorization>
                    </POS:PointOfSale>
                </SOAP-ENV:Body>
            </SOAP-ENV:Envelope>""" % (activity, currency_amount, fields.datetime.now().strftime('%Y-%m-%dT%H:%M:%S'), self.provider_id.terminal_id, self.provider_id.merchant_number, self.reference, card_number, cpn, dbc, self.payment_id.authorization_number)
        request = requests.post(url=url, data=data, headers=headers)
        str_dict = json.dumps(xmltodict.parse(request.content))
        json_data = json.loads(str_dict)
        dict_response = dict_convert(json_data)
        response_body = dict_response['SOAP-ENV:Envelope']['SOAP-ENV:Body']
        if request.status_code == 200:
            if 'POS:PointOfSale' in response_body:
                response_text = response_body['POS:PointOfSale']['POS:statusMessage']
                trans_id = response_body['POS:PointOfSale']['POS:Id']
                if response_body['POS:PointOfSale']['POS:statusCode'] == 'CANCELLED':
                    self._set_canceled(state_message=response_text)
                else:
                    _logger.info(response_text)
                    self._set_error(state_message=response_text)
            else:
                _logger.info(response_body)
                self._set_error(state_message=response_body)
        else:
            raise UserError(_("John Deere Financial Error! : %s !" % dict_response))
