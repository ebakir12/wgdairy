from odoo import models, fields, api, _


class WarehouseOrderpoint(models.Model):
    _inherit = "stock.warehouse.orderpoint"

    order_id = fields.Many2one('sale.order', string="Sale Order")

    _sql_constraints = [
        ('qty_multiple_check', 'CHECK( qty_multiple >= 0 )', 'Qty Multiple must be greater than or equal to zero.'),
        ('product_location_check', 'UNIQUE(product_id, location_id, company_id, order_id)',
         'A replenishment rule already exists for this product at this location for this order.')
    ]


class WarehouseOrderpointCustom(models.Model):
    _name = "stock.warehouse.orderpoint.custom"

    @api.model
    def get_datas(self):

        """Generate or update stock.warehouse.orderpoint records for each sale order from completed field services."""
        ServiceOrder = self.env["project.task"]  # Assuming field service uses project.task
        Orderpoint = self.env["stock.warehouse.orderpoint"]

        # Fetch completed field service orders linked to sale orders under 'Field Service' project
        service_orders = ServiceOrder.search([
            ("state", "=", '1_done'),
            ("sale_order_id", "!=", False),
            ("project_id.is_fsm", "=", True)
        ])

        for service in service_orders:
            if service.id == 1593:
                print('service.sale_order_id', service.sale_order_id)

            sale = service.sale_order_id
            for rec in sale:

                for line in rec.order_line:
                    if line.qty_delivered > 0:
                        if not line.replenish_check:
                            product = line.product_id

                            # Find related warehouse
                            warehouse = rec.warehouse_id

                            Orderpoint.create({
                                "product_id": product.id,
                                "location_id": warehouse.lot_stock_id.id,
                                "company_id": sale.company_id.id,
                                "order_id": rec.id,  # Ensure order-specific tracking
                                "product_min_qty": 0,
                                "product_max_qty": 0,
                                "qty_to_order": line.qty_delivered,
                                "qty_multiple": 1,
                            })

                            line.replenish_check = True
                            line.replenish_quantity = line.qty_delivered
                        else:
                            product = line.product_id
                            warehouse = rec.warehouse_id
                            if line.qty_delivered != line.replenish_quantity:
                                existing_orderpoint = Orderpoint.search([
                                    ("product_id", "=", product.id),
                                    ("location_id", "=", warehouse.lot_stock_id.id),
                                    ("company_id", "=", rec.company_id.id),
                                    ("order_id", "=", rec.id)
                                ], limit=1)



                                if existing_orderpoint:
                                    line.replenish_quantity = line.qty_delivered
                                    existing_orderpoint.qty_to_order = line.qty_delivered - line.replenish_quantity

                    # Create a new orderpoint for this sale order

        return {
            'type': 'ir.actions.act_window',
            'name': _("Product Replenishment"),
            'res_model': 'stock.warehouse.orderpoint',
            'view_mode': 'list',
            'views': [(self.env.ref('custom_project.view_warehouse_orderpoint_tree_fromfield').id, 'tree')],
            'domain': [('order_id', '!=', False), ('qty_to_order', '!=', 0)]

        }
