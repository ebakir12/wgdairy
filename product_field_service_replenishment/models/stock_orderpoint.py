from odoo import models, fields, api, _


class WarehouseOrderpoint(models.Model):
    _inherit = "stock.warehouse.orderpoint"

    order_id = fields.Many2one('sale.order', string="Sale Order")
    partner_id = fields.Many2one(
        'res.partner',
        string="Vendor",
        domain="[('id', 'in', available_sellers)]"  # ✅ Filter vendors based on seller_ids
    )

    available_sellers = fields.Many2many(
        'res.partner',
        compute="_compute_available_sellers",
        store=False  # Dynamic, not stored in DB
    )

    @api.depends('product_id')
    def _compute_available_sellers(self):
        """Compute the list of allowed vendors (sellers) for the selected product."""
        for record in self:
            if record.product_id:
                record.available_sellers = record.product_id.seller_ids.mapped('partner_id')
            else:
                record.available_sellers = False  # No product selected, no vendors available

    @api.onchange('partner_id')
    def onchange_partner_id(self):
        for rec in self:
            supplier_info = rec.product_id._select_seller(partner_id=rec.partner_id)
            rec.supplier_id = supplier_info.id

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

            sale = service.sale_order_id
            for rec in sale:

                for line in rec.order_line:
                    if line.qty_delivered > 0:
                        if not line.replenish_check:
                            product = line.product_id
                            warehouse = rec.warehouse_id
                            supplier_info = line.product_id.seller_ids and line.product_id.seller_ids[0] or False

                            existing_orderpoint = Orderpoint.search([
                                ("product_id", "=", product.id),
                                ("location_id", "=", warehouse.lot_stock_id.id),
                                ("company_id", "=", rec.company_id.id),
                                ("order_id", "=", rec.id)
                            ], limit=1)

                            if existing_orderpoint:

                                existing_orderpoint.write({
                                    "product_min_qty": line.qty_delivered,
                                    "product_max_qty": 0,
                                    "qty_to_order": line.qty_delivered,
                                    'trigger': 'manual',
                                    'partner_id': supplier_info.partner_id.id if supplier_info else False,
                                    'supplier_id': supplier_info.id if supplier_info else False,

                                })
                            else:
                                Orderpoint.create({
                                    "product_id": product.id,
                                    "location_id": warehouse.lot_stock_id.id,
                                    "company_id": sale.company_id.id,
                                    "order_id": rec.id,  # Ensure order-specific tracking
                                    "product_min_qty": line.qty_delivered,
                                    "product_max_qty": 0,
                                    "qty_to_order": line.qty_delivered,
                                    "qty_multiple": 1,
                                    'trigger': 'manual',
                                    'partner_id': supplier_info.partner_id.id if supplier_info else False,
                                    'supplier_id': supplier_info.id if supplier_info else False,

                                })

                            line.replenish_check = True
                            line.replenish_quantity = line.qty_delivered

                    # Create a new orderpoint for this sale order

        return {
            'type': 'ir.actions.act_window',
            'name': _("Product Replenishment"),
            'res_model': 'stock.warehouse.orderpoint',
            'view_mode': 'list',
            'views': [(self.env.ref('product_field_service_replenishment.view_warehouse_orderpoint_tree_fromfield').id,
                       'tree')],
            'domain': [('order_id', '!=', False), ('qty_to_order', '!=', 0)]

        }
