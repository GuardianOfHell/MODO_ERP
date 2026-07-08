from odoo import fields, models


class StockPicking(models.Model):
    _inherit = "stock.picking"

    ua_receiving_source = fields.Selection(
        [
            ("manual", "Вручну"),
            ("supplier_api", "API постачальника / 1С"),
        ],
        string="Джерело приймання",
        default="manual",
    )
    ua_supplier_external_order_ref = fields.Char(string="Зовнішній номер замовлення постачальника", index=True)
    ua_storage_note = fields.Char(string="Примітка розміщення на складі")
