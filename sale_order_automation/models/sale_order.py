from odoo import api, fields, models, exceptions


class SaleOrder(models.Model):
    _inherit = "sale.order"

    warehouse_id = fields.Many2one('stock.warehouse', related='team_id.warehouse_id')

    def action_confirm_so(self):
        for order in self:
            order.action_confirm()
            warehouse = order.warehouse_id
            if warehouse.is_delivery_set_to_done and order.picking_ids: 
                for picking in self.picking_ids:
                    picking.state = 'assigned'
                    for move in picking.move_ids:
                        move.quantity = move.product_uom_qty
                    picking._autoconfirm_picking()
                    # picking.action_set_quantities_to_reservation()
                    # picking.action_confirm()
                    # It's performed down 
                    # picking._action_done()
                    for move_line in picking.move_ids_without_package:
                        move_line.quantity = move_line.product_uom_qty
                    picking._action_done()
                    picking.button_validate()
                    # reserved quantities are gone in v17
                    #for mv_line in picking.move_ids.mapped('move_line_ids'):
                        #if not mv_line.quantity and mv_line.reserved_qty or mv_line.reserved_uom_qty:
                            #mv_line.quantity = mv_line.reserved_qty or mv_line.reserved_uom_qty
            if warehouse.create_invoice and not order.invoice_ids:
                order._create_invoices()
            if warehouse.validate_invoice and order.invoice_ids:
                for invoice in order.invoice_ids:
                    invoice.action_post()
