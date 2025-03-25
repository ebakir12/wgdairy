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
    def generate_orderpoints_from_services(self):

        """Generate or update stock.warehouse.orderpoint records for each sale order from completed field services."""
        ServiceOrder = self.env["project.task"]  # Assuming field service uses project.task
        Orderpoint = self.env["stock.warehouse.orderpoint"]

        # Fetch completed field service orders linked to sale orders under 'Field Service' project
        service_orders = ServiceOrder.search([
            ("stage_id.name", "=", 'Closed task or To Invoice'),
            ("sale_order_id", "!=", False),
            ("project_id.name", "=", "Field Service")
        ])

        for service in service_orders:
            sale = service.sale_order_id  # Get related sale order

            for line in sale.order_line:
                if line.qty_delivered > 0:
                    product = line.product_id

                    # Find related warehouse
                    warehouse = sale.warehouse_id or self.env["stock.warehouse"].search([], limit=1)

                    # Check if an orderpoint already exists for this product, sale order, and location
                    existing_orderpoint = Orderpoint.search([
                        ("product_id", "=", product.id),
                        ("location_id", "=", warehouse.lot_stock_id.id),
                        ("company_id", "=", sale.company_id.id),
                        ("order_id", "=", sale.id)
                    ], limit=1)

                    if existing_orderpoint:
                        # Update existing orderpoint qty_to_order
                        existing_orderpoint.qty_to_order += line.qty_delivered
                        print(
                            f"Updated Orderpoint for {product.name} (Sale Order: {sale.name}), new qty_to_order: {existing_orderpoint.qty_to_order}")
                    else:
                        # Create a new orderpoint for this sale order
                        Orderpoint.create({
                            "product_id": product.id,
                            "location_id": warehouse.lot_stock_id.id,
                            "company_id": sale.company_id.id,
                            "order_id": sale.id,  # Ensure order-specific tracking
                            "product_min_qty": 0,
                            "product_max_qty": 0,
                            "qty_to_order": line.qty_delivered,
                            "qty_multiple": 1,
                        })
                        print(
                            f"Created Orderpoint for {product.name} (Sale Order: {sale.name}) with quantity {line.qty_delivered}")

        return {
            'type': 'ir.actions.act_window',
            'name': _("Replenishment"),
            'res_model': 'stock.warehouse.orderpoint',
            'view_mode': 'list',
        }

