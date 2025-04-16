

/** @odoo-module */

import { listView } from '@web/views/list/list_view';
import { registry } from "@web/core/registry";
import { StockOrderpointListController as Controller } from '@stock/views/stock_orderpoint_list_controller';

export const StockOrderpointListViewcustom = {
    ...listView,
    Controller,
    buttonTemplate: 'product_field_service_replenishment.CustomStockOrderpoint.Buttons',
};

registry.category("views").add("custom_stock_orderpoint_list", StockOrderpointListViewcustom);
