# -*- coding: utf-8 -*-
from odoo import Command
from odoo.addons.account.tests.common import AccountTestInvoicingCommon
from odoo.tests import tagged
from odoo.tests.common import Form
from odoo.exceptions import UserError, ValidationError
from odoo.tools import mute_logger
import psycopg2
from freezegun import freeze_time


@tagged('post_install', '-at_install')
class TestAccountCustomerDeposite(AccountTestInvoicingCommon):
    
    @classmethod
    def setUpClass(cls, chart_template_ref=None):
        super().setUpClass(chart_template_ref=chart_template_ref)
        cls.copy_liability_account = cls.copy_account(cls.company_data['default_account_deferred_revenue'])
        cls.company_data['company'].account_customer_deposit_id = cls.copy_liability_account

        cls.partner_a_child = cls.env['res.partner'].create({
            'name': 'partner_a_child',
            'parent_id': cls.partner_a.id,
            'property_payment_term_id': cls.pay_terms_a.id,
            'property_supplier_payment_term_id': cls.pay_terms_a.id,
            'property_account_receivable_id': cls.company_data['default_account_receivable'].id,
            'property_account_payable_id': cls.company_data['default_account_payable'].id,
            'company_id': False,
        })

    def create_customer_deposite_payment(self, amount, destination_account):
        return self.env['account.payment'].create({
            'amount': amount,
            'payment_type': 'inbound',
            'partner_type': 'customer',
            'partner_id': self.partner_a_child.id,
            'destination_account_id': destination_account.id,
            'is_customer_deposit': True,
        })

    def test_customer_deposite_payment_create(self):
        copy_receivable = self.copy_account(self.company_data['default_account_receivable'])
        payment = self.create_customer_deposite_payment(500.0, copy_receivable)
        receivable_lines = payment.move_id.line_ids.filtered(lambda l: l.account_id == copy_receivable)
        payment.action_post()
        # account changed on receivable line to liability account
        self.assertTrue(receivable_lines.account_id, self.copy_liability_account)

    def test_out_invoice_customer_depositi_utilised(self):
        copy_receivable = self.copy_account(self.company_data['default_account_receivable'])
        payment = self.create_customer_deposite_payment(500.0, copy_receivable)
        payment.action_post()

        # create invoice with 250 amount only
        invoice = self.init_invoice('out_invoice', partner=self.partner_a_child, amounts=[250])
        self.assertTrue(invoice.customer_deposit_amount, 500.0)
        move_form = Form(invoice)
        # on selecting company/parent partner it should calculate the child's deposit amount
        move_form.partner_id = self.partner_a
        move_form.save()

        # parent customer should have 500.0 deposit
        self.assertTrue(invoice.customer_deposit_amount, 500.0)

        amount_residual = invoice.amount_residual
        # utilise the customer deposite amount
        invoice.action_use_customer_deposit()

        # 250.0 customer deposite must be used
        cutsomer_deposite_line = invoice.invoice_line_ids.filtered(lambda l: l.is_cutsomer_deposite_line)
        self.assertTrue(cutsomer_deposite_line)
        # only 250 should be used
        self.assertTrue(cutsomer_deposite_line, 250.0)
        self.assertFalse(invoice.amount_residual)
        
        # add one more invocie line with amount 260.0
        with move_form.invoice_line_ids.new() as line_form:
            line_form.name = "test line 2"
            line_form.price_unit = 260.0
        move_form.save()

        self.assertTrue(invoice.amount_residual, 260.0)

        # again use the customer deposit and
        # now the amount_residual to 10 because the customer has a 500 deposit
        # utilise the customer deposite amount
        invoice.action_use_customer_deposit()
        self.assertTrue(cutsomer_deposite_line.price_total, -500.0)
        # becaus the total of invoice is 250 + 260 = 510
        self.assertTrue(invoice.amount_residual, 10.0)

