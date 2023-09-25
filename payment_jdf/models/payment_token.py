# -*- coding: utf-8 -*-
# Part of Odoo. See COPYRIGHT & LICENSE files for full copyright and licensing details.

from odoo import fields, models, api, _


class PaymentToken(models.Model):
    _inherit = 'payment.token'

    cpn = fields.Char('CPN', copy=False, help="Credit Plan Number")
    dbc_id = fields.Many2one('payment.jdf.dbc', default=lambda self: self.env.ref('payment_jdf.payment_jdf_dbc_purchase', raise_if_not_found=False), string='DBC', copy=False, help="Descriptive Billing Code")

    def _build_display_name(self, *args, max_length=34, should_pad=True, **kwargs):
        """ Build a token name of the desired maximum length with the format `•••• 1234`.

        The payment details are padded on the left with up to four padding characters. The padding
        is only added if there is enough room for it. If not, it is either reduced or not added at
        all. If there is not enough room for the payment details either, they are trimmed from the
        left.

        For a module to customize the display name of a token, it must override this method and
        return the customized display name.

        Note: `self.ensure_one()`

        :param list args: The arguments passed by QWeb when calling this method.
        :param int max_length: The desired maximum length of the token name. The default is `34` to
                               fit the largest IBANs.
        :param bool should_pad: Whether the token should be padded.
        :param dict kwargs: Optional data used in overrides of this method.
        :return: The padded token name.
        :rtype: str
        """
        self.ensure_one()

        display_name = super(PaymentToken, self)._build_display_name(args=args, max_length=max_length, should_pad=should_pad, kwargs=kwargs)
        if self.provider_code == 'jdf' and '••••' in display_name:
            display_name = display_name.replace('••••', '')
        return display_name
