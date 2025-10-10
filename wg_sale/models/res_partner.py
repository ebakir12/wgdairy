# -*- coding: utf-8 -*-

from odoo import models, fields, api, _


class ResPartner(models.Model):
    _inherit = 'res.partner'

    def _get_possible_delivery_addresses(self):
        return list(self._search([('id', 'child_of', self.ids), ('type', '=', 'delivery')]))
