/** @odoo-module **/

import { patch } from "@web/core/utils/patch";
import { MapArchParser } from "@web_map/map_view/map_arch_parser";
import { stringToOrderBy } from "@web/search/utils/order_by";

patch(MapArchParser.prototype, {

    /**
     * override this because code odoo has an error to appending ASC at the end
     * @param {*} node 
     * @param {*} archInfo 
     */
    visitMap(node, archInfo) {
        super.visitMap(...arguments);
        if (node.hasAttribute("default_order")) {
            archInfo.defaultOrder = stringToOrderBy(
                node.getAttribute("default_order") || null
            );
        }
    }

});
